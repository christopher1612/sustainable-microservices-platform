import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "plataforma" / "ejemplos"
FILES = (
    "--jaeger",
    str(EXAMPLES / "alternativa" / "jaeger.json"),
    "--front",
    str(EXAMPLES / "alternativa" / "front.log"),
    "--completo",
)
BALANCE = (
    "--antes",
    str(EXAMPLES / "balance" / "antes.json"),
    "--despues",
    str(EXAMPLES / "balance" / "despues.json"),
)
REPORT_KEYS = {
    "entrada",
    "fixture",
    "completo_declarado",
    "fuentes_de_aristas_sumadas",
    "energia_dispara",
    "advertencia",
    "aristas",
    "pods",
    "energia",
    "silencio_por_arista",
    "recomendacion",
}


def run(*args):
    return subprocess.run(
        [sys.executable, "-m", "plataforma", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


class CliTests(unittest.TestCase):
    def test_silence_example_is_a_readable_result(self):
        result = run("informe", "--ejemplo", "silencio")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn("grafo_incompleto", text)
        self.assertIn("fuentes_distintas", text)
        self.assertIn("k elegido: ninguno", text)
        self.assertIn("No se emite regla.", text)
        self.assertIn("provisional", text)
        self.assertNotIn("ahorro", text)
        self.assertNotIn("k elegido: 2", text)

    def test_fixture_alternatives_stay_separate_and_unmeasured(self):
        result = run("informe", "--ejemplo", "alternativa")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn("R1", text)
        self.assertIn("R2", text)
        self.assertIn("pasan a ser uno", text)
        self.assertIn("siguen separados", text)
        self.assertIn("efecto: no medido", text)
        self.assertIn("Energía: no suministrada. No se lee como cero", text)
        self.assertIn("R4 no dispara", text)
        self.assertIn("R3 no dispara", text)
        self.assertIn("k elegido: ninguno", text)
        self.assertIn("fixture", text)
        self.assertNotIn("Sock Shop", text)
        self.assertNotIn("ahorro", text)

    def test_json_matches_the_silence_reasons(self):
        result = run("informe", "--ejemplo", "silencio", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        motivos = [item["motivo"] for item in payload["recomendacion"]["silencio"]]
        self.assertIn("grafo_incompleto", motivos)
        self.assertEqual(payload["energia_dispara"], False)
        self.assertEqual(payload["fuentes_de_aristas_sumadas"], False)

    def test_missing_file_is_usage_not_silence(self):
        result = run("informe", "--jaeger", "no-existe.json", "--front", "no-existe.log")
        self.assertEqual(result.returncode, 2)
        self.assertIn("no-existe.json", result.stderr)

    def test_complete_cannot_be_declared_without_the_trace_file_and_names_it(self):
        front = ROOT / "plataforma" / "ejemplos" / "silencio" / "front.log"
        result = run("informe", "--front", str(front), "--completo")
        self.assertEqual(result.returncode, 2)
        self.assertIn("completo", result.stderr)
        self.assertIn("--jaeger", result.stderr)


class GuardOptionTests(unittest.TestCase):
    """Each declared guard is an abstention: exit 0, no rule, the guard and its reason named."""

    def assert_abstains(self, result, guard, motivo, texto):
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn("No se emite regla.", text)
        self.assertNotIn("Cambio:", text)
        self.assertIn(f"Guarda {guard}: {motivo}. {texto}", text)

    def test_g1_cpu_as_main_signal_abstains(self):
        result = run("informe", *FILES, "--senal-principal", "cpu_millicores")
        self.assert_abstains(result, "G1", "cpu_o_energia_no_parten_ni_unen", "CPU o energía no parten ni unen servicios.")

    def test_g1_energy_as_main_signal_abstains(self):
        result = run("informe", *FILES, "--senal-principal", "joules")
        self.assert_abstains(result, "G1", "cpu_o_energia_no_parten_ni_unen", "CPU o energía no parten ni unen servicios.")

    def test_g3_network_factor_change_abstains(self):
        result = run("informe", *FILES, "--factor-red-cambio")
        self.assert_abstains(result, "G3", "cambio_de_factor_de_red", "Cambió el factor de red. No hay cambio de diseño.")

    def test_g3_does_not_fire_when_a_design_change_is_declared(self):
        result = run("informe", *FILES, "--factor-red-cambio", "--cambio-de-diseno")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Guarda G3", result.stdout)
        self.assertIn("R1", result.stdout)
        self.assertIn("R2", result.stdout)

    def test_g4_operational_label_abstains_and_is_named(self):
        result = run("informe", *FILES, "--operacional", "keda")
        self.assert_abstains(result, "G4", "operacional", "El patrón se etiqueta como operacional y no se recomienda.")
        self.assertIn("Etiqueta: keda.", result.stdout)
        payload = json.loads(run("informe", *FILES, "--operacional", "keda", "--json").stdout)
        self.assertEqual(payload["recomendacion"]["recomendaciones"], [])
        self.assertEqual(payload["declaraciones"], {"operacional": "keda"})
        guards = {item["guarda"]: item for item in payload["recomendacion"]["silencio"] if item["guarda"]}
        self.assertEqual(guards["G4"]["etiqueta"], "keda")

    def test_without_new_options_the_report_keeps_its_shape(self):
        result = run("informe", *FILES)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("R1 (R1-R2)", result.stdout)
        self.assertIn("R2 (R1-R2)", result.stdout)
        self.assertNotIn("Guarda G", result.stdout)
        self.assertNotIn("Balance", result.stdout)
        self.assertNotIn("Etiqueta", result.stdout)
        payload = json.loads(run("informe", *FILES, "--json").stdout)
        self.assertEqual(set(payload), REPORT_KEYS)
        example = json.loads(run("informe", "--ejemplo", "silencio", "--json").stdout)
        self.assertEqual(set(example), REPORT_KEYS)

    def test_an_example_does_not_take_declarations(self):
        result = run("informe", "--ejemplo", "alternativa", "--operacional", "keda")
        self.assertEqual(result.returncode, 2)
        self.assertIn("declaraciones", result.stderr)


class BalanceOptionTests(unittest.TestCase):
    def test_before_after_on_the_proxy_case_is_a_shift_to_the_provider(self):
        result = run("informe", *FILES, *BALANCE, "--arista", "orders", "user")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn("Balance antes/después de la intervención en orders -> user", text)
        self.assertIn("No entra al disparo.", text)
        self.assertIn("Antes: por pedido completado consumidor 5.81, proveedor 4.98, par 10.79", text)
        self.assertIn("Después: por pedido completado consumidor 4.65, proveedor 7.85, par 12.5", text)
        self.assertIn("Cambio por unidad: consumidor -20.0 %, proveedor +57.6 %, par +15.8 % (tolerancia 1.0 %)", text)
        self.assertIn("Veredicto: desplazamiento hacia el proveedor", text)
        self.assertIn("R1 (R1-R2)", text)
        payload = json.loads(run("informe", *FILES, *BALANCE, "--arista", "orders", "user", "--json").stdout)
        self.assertEqual(payload["balance"]["veredicto"], "desplazamiento hacia el proveedor")
        self.assertEqual(payload["energia_dispara"], False)

    def test_one_window_reports_the_pair_weight(self):
        record = str(EXAMPLES / "balance" / "antes.json")
        result = run("informe", *FILES, "--metricas-pods", record, "--arista", "orders", "user")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = result.stdout
        self.assertIn("Balance de recursos (cpu_ms, namespace sock-shop, 1000 pedido completado). No entra al disparo.", text)
        self.assertIn("Par orders -> user: peso en el namespace 41.8 % (consumidor 22.5 %, proveedor 19.3 %)", text)
        self.assertIn("por pedido completado consumidor 5.81, proveedor 4.98, par 10.79, namespace 25.79", text)
        self.assertIn("Par a -> b: sin datos de pods.", text)

    def test_balance_usage_errors_exit_2(self):
        record = str(EXAMPLES / "balance" / "antes.json")
        cases = {
            "antes": ("--antes", record, "--arista", "orders", "user"),
            "arista": BALANCE,
            "tolerancia": ("--tolerancia", "0.05"),
            "payment": ("--metricas-pods", record, "--arista", "orders", "payment"),
        }
        for needle, extra in cases.items():
            with self.subTest(needle=needle):
                result = run("informe", *FILES, *extra)
                self.assertEqual(result.returncode, 2)
                self.assertIn(needle, result.stderr)


def _write(folder, name, content):
    path = Path(folder) / name
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return str(path)


class ExitCodeTests(unittest.TestCase):
    """One test per documented exit code: 0 report, 1 internal fault, 2 rejected input."""

    def test_help_documents_every_exit_code(self):
        for args in (("--help",), ("informe", "--help")):
            with self.subTest(args=args):
                text = run(*args).stdout
                self.assertIn("Códigos de salida", text)
                for code in ("0 ", "1 ", "2 "):
                    self.assertIn(f"\n  {code}", text)

    def test_0_a_report_with_rules_or_with_an_abstention(self):
        self.assertEqual(run("informe", *FILES).returncode, 0)
        self.assertEqual(run("informe", "--ejemplo", "silencio").returncode, 0)

    def test_2_an_unrecognized_trace_format_is_rejected_not_an_abstention(self):
        with tempfile.TemporaryDirectory() as folder:
            otlp = _write(folder, "otlp.json", {"resourceSpans": []})
            front = _write(folder, "front.log", "")
            result = run("informe", "--jaeger", otlp, "--front", front, "--completo")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("--jaeger", result.stderr)
        self.assertIn("OTLP", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_2_a_list_instead_of_a_jaeger_answer_is_rejected_without_traceback(self):
        with tempfile.TemporaryDirectory() as folder:
            lista = _write(folder, "lista.json", [])
            front = _write(folder, "front.log", "")
            result = run("informe", "--jaeger", lista, "--front", front)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)

    def test_2_reader_errors_name_their_source_not_the_balance(self):
        with tempfile.TemporaryDirectory() as folder:
            nan = _write(folder, "cpu.json", {"status": "success", "data": {"result": [{"metric": {"pod": "p"}, "value": [1, "NaN"]}]}})
            result = run("informe", *FILES, "--cpu", nan)
            kepler = _write(folder, "kepler.json", {"status": "success", "data": {"result": [{"metric": {"pod_name": "p"}}]}})
            other = run("informe", *FILES, "--kepler", kepler)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--cpu", result.stderr)
        self.assertNotIn("Balance", result.stderr)
        self.assertEqual(other.returncode, 2)
        self.assertIn("--kepler", other.stderr)
        self.assertNotIn("Traceback", other.stderr)

    def test_2_a_file_that_is_not_utf8_text_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "front.log"
            binary.write_bytes(b"\xff\xfe\x00binario")
            jaeger = _write(folder, "jaeger.json", {"data": []})
            result = run("informe", "--jaeger", jaeger, "--front", str(binary))
            other = run("informe", "--jaeger", str(binary))
        self.assertEqual((result.returncode, other.returncode), (2, 2))
        self.assertIn("front.log", result.stderr)
        self.assertNotIn("Error interno", result.stderr + other.stderr)

    def test_2_a_balance_record_error_keeps_its_label(self):
        record = str(EXAMPLES / "balance" / "antes.json")
        result = run("informe", *FILES, "--metricas-pods", record, "--arista", "orders", "payment")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Balance de recursos", result.stderr)

    def test_1_an_internal_fault_is_not_a_result(self):
        import cli

        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(cli, "informe_de_fuentes", side_effect=RuntimeError("fallo provocado")):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = cli.main(["informe", *FILES])
        self.assertEqual(code, 1)
        self.assertIn("Error interno", stderr.getvalue())
        self.assertIn("fallo provocado", stderr.getvalue())
        self.assertEqual(stdout.getvalue(), "")


class SourceOptionTests(unittest.TestCase):
    """--front is optional; an omitted source is named, never read as empty."""

    JAEGER = str(EXAMPLES / "alternativa" / "jaeger.json")

    def test_jaeger_alone_is_a_complete_declaration_and_names_the_omitted_log(self):
        result = run("informe", "--jaeger", self.JAEGER, "--completo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("R1 (R1-R2)", result.stdout)
        self.assertIn("Registro del front-end: no suministrado", result.stdout)
        payload = json.loads(run("informe", "--jaeger", self.JAEGER, "--completo", "--json").stdout)
        self.assertEqual(payload["fuentes_omitidas"], ["registro-front"])

    def test_with_both_files_nothing_is_named_as_omitted(self):
        payload = json.loads(run("informe", *FILES, "--json").stdout)
        self.assertNotIn("fuentes_omitidas", payload)

    def test_without_the_trace_file_the_omitted_source_is_named(self):
        result = run("informe", "--front", str(EXAMPLES / "alternativa" / "front.log"))
        self.assertEqual(result.returncode, 2)
        self.assertIn("--jaeger", result.stderr)

    def test_an_example_rejects_every_file_option_instead_of_ignoring_it(self):
        for option in ("--cpu", "--red", "--kepler", "--jaeger-silencio"):
            with self.subTest(option=option):
                result = run("informe", "--ejemplo", "alternativa", option, self.JAEGER)
                self.assertEqual(result.returncode, 2)

    def test_the_silence_example_is_marked_as_a_fixture(self):
        self.assertTrue(json.loads(run("informe", "--ejemplo", "silencio", "--json").stdout)["fixture"])

    def test_plateau_and_silence_durations_reach_r3(self):
        base = ("informe", "--jaeger", self.JAEGER, "--completo", "--jaeger-silencio", self.JAEGER, "--json")
        default = json.loads(run(*base).stdout)
        longer = json.loads(run(*base, "--duracion-meseta", "300", "--duracion-silencio", "60").stdout)
        row = longer["silencio_por_arista"][0]
        self.assertEqual((row["duracion_meseta_s"], row["duracion_silencio_s"]), (300.0, 60.0))
        rules = lambda report: [item["regla"] for item in report["recomendacion"]["recomendaciones"]]
        self.assertIn("R3", rules(default))
        self.assertIn("R3", rules(longer))
        r3 = [item for item in longer["recomendacion"]["recomendaciones"] if item["regla"] == "R3"][0]
        self.assertEqual(r3["q_superados"], [0.25, 0.5, 1.0])

    def test_durations_need_a_silence_window_and_must_be_positive(self):
        result = run("informe", "--jaeger", self.JAEGER, "--duracion-meseta", "300")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--jaeger-silencio", result.stderr)
        result = run("informe", "--jaeger", self.JAEGER, "--jaeger-silencio", self.JAEGER, "--duracion-silencio", "0")
        self.assertEqual(result.returncode, 2)


class RenderTests(unittest.TestCase):
    def test_a_missing_requirement_is_not_called_a_guard(self):
        text = run("informe", "--ejemplo", "silencio").stdout
        self.assertIn("Requisito no cumplido: grafo_incompleto.", text)
        self.assertNotIn("Guarda ninguna", text)

    def test_the_warning_matches_the_validation_state(self):
        text = run("informe", "--ejemplo", "alternativa").stdout
        self.assertNotIn("Ninguna está validada", text)
        self.assertIn("Solo R2 tiene un efecto", text)
        self.assertIn("Condición de realización: El proveedor compone la lectura agregada", text)
        self.assertIn("Estado de la regla: verificada.", text)
        self.assertIn("Estado de la regla: provisional.", text)


class ValidarTests(unittest.TestCase):
    """validar reads the platform documents; a rejected document exits 2 naming the file and the field."""

    def setUp(self):
        from modelo.apoyo_pruebas import informe_minimo, observacion_minima

        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.observacion = observacion_minima()
        self.informe = informe_minimo()

    def tearDown(self):
        self._tmp.cleanup()

    def test_valid_documents_exit_0(self):
        for nombre, documento in (("o.json", self.observacion), ("i.json", self.informe)):
            with self.subTest(nombre):
                result = run("validar", _write(self.dir, nombre, documento))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Válido: plataforma/", result.stdout)
        result = run("validar", str(ROOT / "plataforma" / "catalogo" / "catalogo.json"))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_an_invalid_field_exits_2_with_file_and_field(self):
        self.observacion["fuentes"][0]["truncada"] = "false"
        path = _write(self.dir, "o.json", self.observacion)
        result = run("validar", path)
        self.assertEqual(result.returncode, 2)
        self.assertIn(path, result.stderr)
        self.assertIn("fuentes[0].truncada", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_unknown_major_version_and_unknown_document_exit_2(self):
        self.informe["version"] = "2.0.0"
        result = run("validar", _write(self.dir, "i.json", self.informe))
        self.assertEqual(result.returncode, 2)
        self.assertIn("MAYOR 2", result.stderr)
        for contenido in ("[]", "{", '{"esquema": "otro"}'):
            with self.subTest(contenido=contenido):
                self.assertEqual(run("validar", _write(self.dir, "x.json", contenido)).returncode, 2)
        self.assertEqual(run("validar", str(self.dir / "no-existe.json")).returncode, 2)

    def test_a_later_minor_version_is_read_with_a_warning(self):
        from modelo.informe import VERSION

        mayor, menor, _ = VERSION.split(".")
        self.informe["version"] = f"{mayor}.{int(menor) + 1}.0"  # un MENOR posterior al que conoce el lector
        self.informe["campo_nuevo"] = True
        result = run("validar", _write(self.dir, "i.json", self.informe))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Aviso:", result.stdout)


if __name__ == "__main__":
    unittest.main()

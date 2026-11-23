package works.weave.socks.orders.middleware;

import org.springframework.cloud.sleuth.Span;
import org.springframework.cloud.sleuth.Tracer;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.ClientHttpResponse;
import org.springframework.util.StreamUtils;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

/**
 * Observation-only: annotate Zipkin client spans with request and response
 * sizes. Does not change the HTTP path, body or status.
 *
 * Tags (the names the diagnosis platform reads):
 *   http.request.size, http.response.size  body bytes as sent and as received;
 *       SimpleClientHttpRequestFactory does not decompress, so the size is the
 *       payload on the wire, uncompressed unless Content-Encoding says otherwise;
 *   http.response.hash                     SHA-256 of the response body bytes;
 *   http.response.content_encoding         Content-Encoding of the response, or
 *       "identity" when absent;
 *   k8s.pod.name                           the pod name (HOSTNAME), the instance.
 */
public class SizeTagInterceptor implements ClientHttpRequestInterceptor {
    static final String INSTANCE = System.getenv("HOSTNAME");
    private final Tracer tracer;

    public SizeTagInterceptor(Tracer tracer) {
        this.tracer = tracer;
    }

    @Override
    public ClientHttpResponse intercept(HttpRequest request, byte[] body, ClientHttpRequestExecution execution)
            throws IOException {
        ClientHttpResponse response = execution.execute(request, body);
        if (tracer == null) {
            return response;
        }
        Span span = tracer.getCurrentSpan();
        if (span == null) {
            return response;
        }
        int requestBytes = body == null ? 0 : body.length;
        span.tag("http.request.size", Integer.toString(requestBytes));
        byte[] payload = StreamUtils.copyToByteArray(response.getBody());
        span.tag("http.response.size", Integer.toString(payload.length));
        String hash = sha256(payload);
        if (hash != null) {
            span.tag("http.response.hash", hash);
        }
        String encoding = response.getHeaders().getFirst("Content-Encoding");
        span.tag("http.response.content_encoding", encoding == null ? "identity" : encoding);
        if (INSTANCE != null) {
            span.tag("k8s.pod.name", INSTANCE);
        }
        return new ReplayResponse(response, payload);
    }

    static String sha256(byte[] data) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(data);
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                hex.append(Character.forDigit((b >> 4) & 0xf, 16)).append(Character.forDigit(b & 0xf, 16));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException e) {
            return null;
        }
    }

    private static final class ReplayResponse implements ClientHttpResponse {
        private final ClientHttpResponse delegate;
        private final byte[] payload;

        ReplayResponse(ClientHttpResponse delegate, byte[] payload) {
            this.delegate = delegate;
            this.payload = payload;
        }

        @Override
        public InputStream getBody() {
            return new ByteArrayInputStream(payload);
        }

        @Override
        public org.springframework.http.HttpHeaders getHeaders() {
            return delegate.getHeaders();
        }

        @Override
        public org.springframework.http.HttpStatus getStatusCode() throws IOException {
            return delegate.getStatusCode();
        }

        @Override
        public int getRawStatusCode() throws IOException {
            return delegate.getRawStatusCode();
        }

        @Override
        public String getStatusText() throws IOException {
            return delegate.getStatusText();
        }

        @Override
        public void close() {
            delegate.close();
        }
    }
}

package works.weave.socks.orders.middleware;

import org.springframework.cloud.sleuth.Span;
import org.springframework.cloud.sleuth.Tracer;
import org.springframework.web.servlet.handler.HandlerInterceptorAdapter;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

/**
 * Observation-only: tag the server span that Sleuth's TraceFilter opened for
 * the request with the pod name (k8s.pod.name = HOSTNAME), so that every span
 * of orders carries its instance. Runs inside the MVC handler chain, where the
 * server span is the current one; does not change the request or the response.
 */
public class InstanceTagInterceptor extends HandlerInterceptorAdapter {
    private final Tracer tracer;

    public InstanceTagInterceptor(Tracer tracer) {
        this.tracer = tracer;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        if (tracer != null && SizeTagInterceptor.INSTANCE != null) {
            Span span = tracer.getCurrentSpan();
            if (span != null) {
                span.tag("k8s.pod.name", SizeTagInterceptor.INSTANCE);
            }
        }
        return true;
    }
}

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

/**
 * Observation-only: annotate Zipkin client spans with request and response
 * sizes. Does not change the HTTP path, body or status.
 */
public class SizeTagInterceptor implements ClientHttpRequestInterceptor {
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
        return new ReplayResponse(response, payload);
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

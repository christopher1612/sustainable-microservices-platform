package works.weave.socks.orders.config;

import org.springframework.cloud.sleuth.Tracer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.handler.MappedInterceptor;
import works.weave.socks.orders.middleware.InstanceTagInterceptor;

/** Observation-only: registers InstanceTagInterceptor for every path (as WebMvcConfig does for its monitor). */
@Configuration
public class ObservationWebConfig {
    @Bean
    public MappedInterceptor instanceTagMappedInterceptor(Tracer tracer) {
        return new MappedInterceptor(new String[]{"/**"}, new InstanceTagInterceptor(tracer));
    }
}

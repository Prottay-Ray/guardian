package io.github.prottayray.guardian.example.payment;

import jakarta.servlet.Filter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Objects;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Lets only the payment provider say that a payment was received. Guardian finds the run of a message, but it cannot
 * know who sent it. A real provider signs its messages, and this is the place to check the signature.
 */
@Configuration
class ProviderAuthentication {

    /** Guardian has the order -50, and must only see messages that really come from the provider. */
    private static final int BEFORE_GUARDIAN = -100;

    @Bean
    FilterRegistrationBean<Filter> providerFilter(@Value("${payment.provider-secret}") String secret) {
        FilterRegistrationBean<Filter> registration = new FilterRegistrationBean<>((request, response, chain) -> {
            String received = ((HttpServletRequest) request).getHeader("Provider-Secret");
            if (isEqual(secret, Objects.requireNonNullElse(received, ""))) {
                chain.doFilter(request, response);
            } else {
                ((HttpServletResponse) response).sendError(HttpServletResponse.SC_UNAUTHORIZED);
            }
        });
        registration.addUrlPatterns("/payments/received");
        registration.setOrder(BEFORE_GUARDIAN);
        return registration;
    }

    /** Takes the same time wherever the difference is, so nobody can find the secret letter by letter. */
    private static boolean isEqual(String secret, String received) {
        return MessageDigest.isEqual(
                secret.getBytes(StandardCharsets.UTF_8), received.getBytes(StandardCharsets.UTF_8));
    }
}

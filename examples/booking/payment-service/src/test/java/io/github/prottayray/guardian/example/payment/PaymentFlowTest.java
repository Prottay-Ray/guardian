package io.github.prottayray.guardian.example.payment;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import io.github.prottayray.guardian.spring.test.GuardianFlows;
import io.github.prottayray.guardian.spring.test.GuardianTester;
import io.github.prottayray.guardian.spring.test.TestUser;
import java.time.Duration;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

/** Tests the flow with this service alone. Neither guardian-server nor Redis nor the booking service has to run. */
@SpringBootTest
@AutoConfigureMockMvc
@GuardianFlows("file:../flow.json")
class PaymentFlowTest {

    @Autowired
    private MockMvc mvc;

    @Autowired
    private GuardianTester guardian;

    @Test
    void userPaysThePriceOfTheBooking() throws Exception {
        TestUser user = userWithBooking("b-1", 40);

        mvc.perform(pay("b-1", 40).cookie(user.cookie())).andExpect(status().isOk());

        assertThat(user).isAt("Pay").hasValue("bookingId", "b-1");
    }

    @Test
    void userCannotPayLess() throws Exception {
        TestUser user = userWithBooking("b-2", 40);

        mvc.perform(pay("b-2", 1).cookie(user.cookie()))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.code").value("FLOW_VIOLATION"));

        assertThat(user).isAt("Create booking");
    }

    @Test
    void userCannotPayWithoutBooking() throws Exception {
        TestUser user = guardian.newUser();

        mvc.perform(pay("b-3", 40).cookie(user.cookie())).andExpect(status().isConflict());

        assertThat(user).hasNoRun();
    }

    @Test
    void userCannotPayAfterHalfAnHour() throws Exception {
        TestUser user = userWithBooking("b-4", 40).letTimePass(Duration.ofMinutes(31));

        mvc.perform(pay("b-4", 40).cookie(user.cookie())).andExpect(status().isConflict());
    }

    /** The provider sends no cookie of the user. */
    @Test
    void messageOfTheProviderFindsTheRun() throws Exception {
        TestUser user = guardian.newUser()
                .after("Pay", Map.of("bookingId", "b-5", "price", 40, "paymentId", "p-5"));

        mvc.perform(received("p-5", 1)).andExpect(status().isConflict());
        mvc.perform(received("unknown", 40)).andExpect(status().isConflict());
        assertThat(user).isAt("Pay");

        mvc.perform(received("p-5", 40)).andExpect(status().isNoContent());
        assertThat(user).isAt("Payment received");
    }

    /** The booking service starts the flow. This is where its part ends. */
    private TestUser userWithBooking(String id, int price) {
        return guardian.newUser().after("Create booking", Map.of("bookingId", id, "price", price));
    }

    private static MockHttpServletRequestBuilder pay(String bookingId, int amount) {
        return post("/payments")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"bookingId\": \"%s\", \"amount\": %d}".formatted(bookingId, amount));
    }

    private static MockHttpServletRequestBuilder received(String paymentId, int amount) {
        return post("/payments/received")
                .header("Provider-Secret", "only-for-this-example")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"paymentId\": \"%s\", \"amount\": %d}".formatted(paymentId, amount));
    }
}

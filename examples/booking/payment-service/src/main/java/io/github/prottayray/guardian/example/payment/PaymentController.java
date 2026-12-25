package io.github.prottayray.guardian.example.payment;

import io.github.prottayray.guardian.spring.FlowContext;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** Believes what the request says about the booking and its price. The flow checks both before this code runs. */
@RestController
class PaymentController {

    private static final Logger log = LoggerFactory.getLogger(PaymentController.class);

    private final FlowContext flowContext;

    PaymentController(FlowContext flowContext) {
        this.flowContext = flowContext;
    }

    @PostMapping("/payments")
    Payment pay(@RequestBody NewPayment request) {
        Payment payment = new Payment(UUID.randomUUID().toString(), request.bookingId(), request.amount());

        // The flow finds this run by the ID when the provider says that the payment was received.
        flowContext.put("paymentId", payment.id());
        return payment;
    }

    /** The provider calls this. It has no cookie of the user, and still the context is that of the right booking. */
    @PostMapping("/payments/received")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void received(@RequestBody ReceivedPayment message) {
        String bookingId = flowContext.get("bookingId", String.class).orElse("unknown");
        log.info("Received payment {} for booking {}", message.paymentId(), bookingId);
    }

    record NewPayment(String bookingId, int amount) {}

    record ReceivedPayment(String paymentId, int amount) {}

    record Payment(String id, String bookingId, int amount) {}
}

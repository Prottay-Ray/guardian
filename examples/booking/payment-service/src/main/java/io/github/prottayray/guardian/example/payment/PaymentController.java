package io.github.prottayray.guardian.example.payment;

import io.github.prottayray.guardian.spring.FlowContext;
import java.util.UUID;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

/** Believes what the request says about the booking and its price. The flow checks both before this code runs. */
@RestController
class PaymentController {

    private final FlowContext flowContext;

    PaymentController(FlowContext flowContext) {
        this.flowContext = flowContext;
    }

    @PostMapping("/payments")
    Payment pay(@RequestBody NewPayment request) {
        Payment payment = new Payment(UUID.randomUUID().toString(), request.bookingId(), request.amount());
        flowContext.put("paymentId", payment.id());
        return payment;
    }

    record NewPayment(String bookingId, int amount) {}

    record Payment(String id, String bookingId, int amount) {}
}

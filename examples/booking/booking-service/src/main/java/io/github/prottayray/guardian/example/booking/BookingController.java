package io.github.prottayray.guardian.example.booking;

import io.github.prottayray.guardian.spring.FlowContext;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** Has no check that a booking was paid before it is confirmed. That is the job of the flow. */
@RestController
class BookingController {

    private static final Logger log = LoggerFactory.getLogger(BookingController.class);
    private static final Map<String, Integer> PRICES = Map.of("concert", 40, "museum", 15);

    private final Map<String, Booking> bookings = new ConcurrentHashMap<>();
    private final FlowContext flowContext;

    BookingController(FlowContext flowContext) {
        this.flowContext = flowContext;
    }

    @PostMapping("/bookings")
    @ResponseStatus(HttpStatus.CREATED)
    Booking book(@RequestBody NewBooking request) {
        int price = Optional.ofNullable(PRICES.get(request.event())).orElseThrow(BookingController::notFound);
        Booking booking = new Booking(UUID.randomUUID().toString(), request.event(), price, Booking.Status.OPEN);

        // The payment service compares these with what the user wants to pay.
        flowContext.put("bookingId", booking.id());
        flowContext.put("price", booking.price());

        bookings.put(booking.id(), booking);
        return booking;
    }

    @PostMapping("/bookings/{id}/confirm")
    Booking confirm(@PathVariable String id) {
        Booking booking = Optional.ofNullable(bookings.computeIfPresent(id, (key, open) -> open.confirm()))
                .orElseThrow(BookingController::notFound);

        // The payment service stored it. The two services never call each other.
        String paymentId = flowContext.get("paymentId", String.class).orElse("none");
        log.info("Confirmed booking {} with payment {}", id, paymentId);
        return booking;
    }

    private static ResponseStatusException notFound() {
        return new ResponseStatusException(HttpStatus.NOT_FOUND);
    }

    record NewBooking(String event) {}
}

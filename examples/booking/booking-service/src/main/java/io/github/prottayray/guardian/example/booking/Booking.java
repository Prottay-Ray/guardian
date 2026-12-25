package io.github.prottayray.guardian.example.booking;

record Booking(String id, String event, int price, Status status) {

    enum Status {
        OPEN,
        CONFIRMED
    }

    Booking confirm() {
        return new Booking(id, event, price, Status.CONFIRMED);
    }
}

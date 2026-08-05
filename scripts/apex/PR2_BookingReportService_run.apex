List<PR2_Booking__c> bookings = PR2_BookingReportService.getBookingReportData();

for (PR2_Booking__c b : bookings) {
    Map<String, Object> row = new Map<String, Object>{
        'reference' => b.Booking_Reference__c,
        'passenger' => b.Passenger__r != null ? b.Passenger__r.Name : null,
        'flight' => b.Flight__r != null ? b.Flight__r.Name : null,
        'status' => b.Booking_Status__c,
        'amount' => b.Total_Amount__c,
        'date' => b.Booking_Date__c != null ? String.valueOf(b.Booking_Date__c) : null,
        'paymentStatus' => b.Payment_Status__c
    };
    System.debug('PR2_BOOKING_JSON:' + JSON.serialize(row));
}

List<PR2_Booking__c> bookings = PR2_BookingService.getAllBookings();
for (PR2_Booking__c b : bookings) {
    System.debug(
        'Booking ' + b.Name +
        ' (' + b.Booking_Reference__c + ')' +
        ' | Passenger: ' + (b.Passenger__r != null ? b.Passenger__r.Name : null) +
        ' | Flight: ' + (b.Flight__r != null ? b.Flight__r.Name : null) +
        ' | Status: ' + b.Booking_Status__c +
        ' | Total Amount: ' + b.Total_Amount__c +
        ' | Booking Date: ' + b.Booking_Date__c
    );
}
System.debug('Total Bookings: ' + bookings.size());

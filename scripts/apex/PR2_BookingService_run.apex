List<PR2_Booking__c> bookings = PR2_BookingService.getAllBookings();
for (PR2_Booking__c b : bookings) {
    System.debug(
        'Booking ' + b.Name +
        ' | Passenger: ' + (b.Passenger__r != null ? b.Passenger__r.Name : null) +
        ' | Flight: ' + (b.Flight__r != null ? b.Flight__r.Name : null) +
        ' | Status: ' + b.Status__c +
        ' | Amount: ' + b.Amount__c
    );
}
System.debug('Total Bookings: ' + bookings.size());

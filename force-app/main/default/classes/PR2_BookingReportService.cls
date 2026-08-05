public with sharing class PR2_BookingReportService {
    public static List<PR2_Booking__c> getBookingReportData() {
        return [
            SELECT Booking_Reference__c, Passenger__r.Name, Flight__r.Name,
                   Booking_Status__c, Total_Amount__c, Booking_Date__c,
                   Payment_Status__c
            FROM PR2_Booking__c
            ORDER BY Booking_Date__c DESC NULLS LAST
        ];
    }
}

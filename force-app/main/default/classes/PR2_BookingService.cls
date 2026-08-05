public with sharing class PR2_BookingService {
    // Field list assumed from naming conventions; not yet validated against
    // an `sf sobject describe --sobject PR2_Booking__c` output because no
    // Salesforce org was reachable from this environment. Verify and adjust
    // before relying on this in production.
    public static List<PR2_Booking__c> getAllBookings() {
        return [
            SELECT Id, Name, Passenger__c, Passenger__r.Name, Flight__c,
                   Flight__r.Name, Status__c, Amount__c, Booking_Date__c
            FROM PR2_Booking__c
            ORDER BY Name
        ];
    }
}

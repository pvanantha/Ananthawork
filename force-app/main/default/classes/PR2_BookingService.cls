public with sharing class PR2_BookingService {
    // Field names verified against the org's actual PR2_Booking__c schema
    // (Setup > Object Manager > PR2 Booking > Fields & Relationships).
    // Not yet deployed or executed here: this environment has no network
    // access to the org.
    public static List<PR2_Booking__c> getAllBookings() {
        return [
            SELECT Id, Name, Booking_Reference__c, Booking_Date__c,
                   Booking_Status__c, Booking_Channel__c, Trip_Type__c,
                   Class_of_Travel__c, Seat_Number__c, Baggage_Allowance_KG__c,
                   Total_Amount__c, Payment_Method__c, Payment_Status__c,
                   Contact_Email__c, Contact_Phone__c,
                   Passenger__c, Passenger__r.Name,
                   Flight__c, Flight__r.Name
            FROM PR2_Booking__c
            ORDER BY Booking_Date__c DESC NULLS LAST
        ];
    }
}

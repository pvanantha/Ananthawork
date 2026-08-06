public with sharing class PR2_BookingLWCController {
    @AuraEnabled(cacheable=true)
    public static List<PR2_Booking__c> getBookings() {
        return [
            SELECT Booking_Reference__c, Passenger__r.Name, Flight__r.Name,
                   Booking_Status__c, Total_Amount__c, Booking_Date__c
            FROM PR2_Booking__c
            ORDER BY Booking_Date__c DESC NULLS LAST
        ];
    }

    @AuraEnabled(cacheable=true)
    public static Map<String, Object> getBookingSummary() {
        List<PR2_Booking__c> bookings = getBookings();
        Decimal totalRevenue = 0;
        Map<String, Integer> statusCounts = new Map<String, Integer>();

        for (PR2_Booking__c b : bookings) {
            totalRevenue += (b.Total_Amount__c != null ? b.Total_Amount__c : 0);
            String status = b.Booking_Status__c;
            statusCounts.put(status, (statusCounts.containsKey(status) ? statusCounts.get(status) : 0) + 1);
        }

        Map<String, Object> summary = new Map<String, Object>();
        summary.put('totalBookings', bookings.size());
        summary.put('totalRevenue', totalRevenue);
        summary.put('statusCounts', statusCounts);
        return summary;
    }
}
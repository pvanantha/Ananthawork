# PR2 Booking Service - SkyBook Salesforce Project

An Apex service for the `PR2_Booking__c` custom object that queries and
reports on airline booking data — passenger, flight, status, payment, and
fare details — for the SkyBook Salesforce org.

## Project Structure

```
force-app/main/default/classes/   Apex classes (PR2_BookingService and metadata)
scripts/apex/                     Anonymous Apex scripts for ad-hoc runs (sf apex run)
reports/                          Exported reports and query output
```

`PR2_BookingService.getAllBookings()` queries `PR2_Booking__c` (with the
related `Passenger__r` and `Flight__r` records) ordered by booking date,
most recent first.

## Usage

Deploy the Apex class to a target org:

```
sf project deploy start --target-org <org-alias>
```

Run the sample script against the org to list all bookings:

```
sf apex run --file scripts/apex/PR2_BookingService_run.apex --target-org <org-alias>
```

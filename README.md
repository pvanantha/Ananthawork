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

`PR2_BookingReportService.getBookingReportData()` queries the same object
for the fields used in the business-facing booking report (reference,
passenger, flight, status, amount, date, payment status).

## Usage

Deploy an Apex class to a target org:

```
sf project deploy start --target-org <org-alias>
```

Run the sample script against the org to list all bookings:

```
sf apex run --file scripts/apex/PR2_BookingService_run.apex --target-org <org-alias>
```

### Generating the Booking Report

`scripts/generate_booking_report.py` deploys `PR2_BookingReportService`,
runs it against a target org, and renders the results as
`reports/PR2_Booking_Report.md` — a business-formatted report with an
executive summary, a status breakdown table, detailed bookings grouped by
status, and key observations.

```
python3 scripts/generate_booking_report.py --org PR1Org
```

Requires the Salesforce CLI (`sf`) authenticated against the target org.
Pass `--skip-deploy` to reuse an already-deployed class, or `--input
<file.json>` to render the report from a pre-extracted list of records
instead of querying live.

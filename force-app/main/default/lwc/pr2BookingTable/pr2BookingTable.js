import { LightningElement, wire } from 'lwc';
import getBookings from '@salesforce/apex/PR2_BookingLWCController.getBookings';

const COLUMNS = [
    { label: 'Reference', fieldName: 'Booking_Reference__c' },
    { label: 'Passenger', fieldName: 'PassengerName' },
    { label: 'Flight', fieldName: 'FlightName' },
    { label: 'Status', fieldName: 'Booking_Status__c' },
    { label: 'Amount', fieldName: 'Total_Amount__c', type: 'currency' },
    { label: 'Date', fieldName: 'Booking_Date__c', type: 'date' }
];

export default class Pr2BookingTable extends LightningElement {
    columns = COLUMNS;
    bookings = [];

    @wire(getBookings)
    wiredBookings({ data, error }) {
        if (data) {
            this.bookings = data.map(row => ({
                ...row,
                PassengerName: row.Passenger__r ? row.Passenger__r.Name : '',
                FlightName: row.Flight__r ? row.Flight__r.Name : ''
            }));
        } else if (error) {
            console.error('Error loading bookings', error);
        }
    }
}
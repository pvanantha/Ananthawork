import { LightningElement, wire } from 'lwc';
import getBookingSummary from '@salesforce/apex/PR2_BookingLWCController.getBookingSummary';

export default class Pr2BookingSummary extends LightningElement {
    summary = {};

    @wire(getBookingSummary)
    wiredSummary({ data, error }) {
        if (data) {
            this.summary = data;
        } else if (error) {
            console.error('Error loading summary', error);
        }
    }
}
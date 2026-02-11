import { Component, EventEmitter, Input, OnInit, OnChanges, Output } from '@angular/core';
import { debounceTime, Subject } from 'rxjs';
import { ChipModule } from 'primeng/chip';
import { PanelModule } from 'primeng/panel';

import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { CompassService } from '../../compass.service';
import { CompassApi } from '../../compass.api';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';
import { iCompassClient, iCompassAdvisor } from '../../compass.interface';
import { AdvisorsChips } from '../advisors-chips/advisors-chips';

@Component({
	selector: 'app-client-info',
	imports: [
		SharedModule,
		ChipModule,
		PanelModule,
		AdvisorsChips,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './client-info.html',
	styleUrl: './client-info.scss',
})
export class ClientInfo extends BaseAppComponent implements OnInit, OnChanges {
	@Input() hideContent: boolean = false;
	@Input() collapsed: boolean = false;  // Support both collapsed and hideContent
	@Input() compass: any;
	@Input() client: iCompassClient | undefined;
	public advisors: iSelectOption[] = [];
	public clientName: string = '';
	public lastMeeting: string = '';
	public dateOfBirth: string = '';
	public meetingAttendees: iCompassAdvisor[] = [];
	public preparedBy: iCompassAdvisor[] = [];

	@Output() onChange: EventEmitter<any> = new EventEmitter<any>();
	private changeSubject: Subject<any> = new Subject<any>();

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
		this.loadAdvisors();
		this.initializeFields();
	}

	ngOnChanges(): void {
		// Re-initialize fields when compass input changes
		console.log('ClientInfo ngOnChanges - compass data:', this.compass);
		this.initializeFields();
	}

	private initializeFields(): void {
		console.log('ClientInfo initializeFields - compass:', this.compass);
		console.log('Compass keys:', Object.keys(this.compass || {}));
		
		// Check for saved fields (meeting_attendees, prepared_by exist directly)
		if (this.compass?.meeting_attendees !== undefined || this.compass?.prepared_by !== undefined) {
			// Use saved field values
			this.clientName = this.compass.client_name || '';
			this.dateOfBirth = this.compass.date_of_birth || '';
			this.lastMeeting = this.compass.last_meeting || '';
			this.meetingAttendees = this.compass.meeting_attendees || [];
			this.preparedBy = this.compass.prepared_by || [];
			console.log('ClientInfo initialized from saved fields:', {
				clientName: this.clientName,
				meetingAttendees: this.meetingAttendees,
				preparedBy: this.preparedBy
			});
		} else if (this.compass?.household?.clients?.length > 0) {
			// Fall back to structured data from initial load
			const client = this.compass.household.clients[0];
			this.clientName = `${client.firstName || ''} ${client.lastName || ''}`.trim();
			this.dateOfBirth = client.dateOfBirth || '';
			
			if (this.compass?.meeting) {
				this.lastMeeting = this.compass.meeting.date || '';
				// Initialize from meeting structure if available
				if (this.compass.meeting.attendees) {
					this.meetingAttendees = this.compass.meeting.attendees.map((a: any) => a.displayName || a);
				}
				if (this.compass.meeting.preparedBy) {
					this.preparedBy = this.compass.meeting.preparedBy.map((a: any) => a.displayName || a);
				}
			}
		} else if (this.client) {
			// Support client input from other branch
			this.clientName = `${this.client.firstName || ''} ${this.client.lastName || ''}`.trim();
			this.dateOfBirth = this.client.dateOfBirth || '';
		}
		
		this.refresh();
	}

	public async loadAdvisors() {
		const advs = await this.compassService.getAdvisors();
		this.advisors = advs
			.map(advisor => {
				return {
					label: advisor.displayName || '',
					value: advisor.userId || ''
				};
			});
	}

	public onFieldChange(field: string, value: any) {
		console.log("field change ", field, "value:", value);
		
		// Update the local field value immediately
		switch(field) {
			case 'client_name':
				this.clientName = value;
				break;
			case 'last_meeting':
				this.lastMeeting = value;
				break;
			case 'date_of_birth':
				this.dateOfBirth = value;
				break;
			case 'meeting_attendees':
				// Handle both object format from chips and direct array
				this.meetingAttendees = value.value || value;
				// Always emit just the array value
				value = this.meetingAttendees;
				break;
			case 'prepared_by':
				// Handle both object format from chips and direct array
				this.preparedBy = value.value || value;
				// Always emit just the array value
				value = this.preparedBy;
				break;
		}
		
		this.changeSubject.next({ field, value });
	}

}

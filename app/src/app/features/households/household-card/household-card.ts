import { Component, EventEmitter, Input, OnChanges, OnInit, Output } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { iActivity, iHousehold } from '../household.interface';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { HouseholdService } from '../household.service';
import { HouseholdApi } from '../household.api';

@Component({
	selector: 'app-household-card',
	imports: [
		SharedModule,
	],
	providers: [
		HouseholdApi, HouseholdService,
	],
	templateUrl: './household-card.html',
	styleUrl: './household-card.scss',
})
export class HouseholdCard extends BaseAppComponent implements OnInit, OnChanges {
	@Input() household?: iHousehold;
	@Output() createCompass: EventEmitter<string> = new EventEmitter<string>();
	public loadingMeetings: boolean = false;
	public meetings: iActivity[] = [];
	public defaultActivityId?: string;
	public manualActivityId: string = '';
	public loadingManualActivity: boolean = false;
	public manualActivityError: string = '';

	constructor(
		private service: HouseholdService,
	) { super(); }

	ngOnInit(): void {
		this.refreshMeetings();
	}
	ngOnChanges(): void {
		this.refreshMeetings();
	}

	public refreshMeetings() {
		if(!this.household) return;
		this.loadingMeetings = true;
		this.refresh();
		this.service
			.getActivitiesByClientId(this.household?.household_id)
			.subscribe({
				next: (rs) => {
					this.defaultActivityId = rs[0]?.id;
					this.meetings = rs;
					this.loadingMeetings = false;
					this.refresh();
				}
			});
	}

	public createDefaultCompass() {
		// If we have an activity, use it; otherwise use a generated ID for the household
		const compassId = this.defaultActivityId || `compass-${this.household?.household_id}-${Date.now()}`;
		this.createCompass.emit(compassId);
	}
	public createCompassById(activityId: string) {
		this.createCompass.emit(activityId);
	}

	public async lookupAndCreateCompass() {
		if (!this.manualActivityId) return;
		
		this.loadingManualActivity = true;
		this.manualActivityError = '';
		
		// Extract ID from URL if user pasted a full URL
		let activityId = this.manualActivityId.trim();
		
		// Check if it's a URL (contains redtailtechnology.com/activities/)
		const urlPattern = /(?:redtailtechnology\.com\/activities\/|\/activities\/)(\d+)/i;
		const urlMatch = activityId.match(urlPattern);
		
		if (urlMatch) {
			// Extract the ID from the URL
			activityId = urlMatch[1];
		} else if (activityId.includes('http')) {
			// It looks like a URL but not in the expected format
			this.manualActivityError = 'Invalid URL format. Please paste a Redtail activity URL or enter the activity ID directly.';
			this.loadingManualActivity = false;
			return;
		}
		
		// Validate that we have a numeric ID
		if (!/^\d+$/.test(activityId)) {
			this.manualActivityError = 'Invalid activity ID. Please enter a numeric ID or paste a Redtail activity URL.';
			this.loadingManualActivity = false;
			return;
		}
		
		try {
			// First, try to fetch the activity from Redtail to validate it exists
			const activityExists = await this.service.validateRedtailActivity(activityId).toPromise();
			
			if (activityExists) {
				// If activity is valid, create compass with it
				this.createCompass.emit(activityId);
				this.manualActivityId = ''; // Clear input after success
			} else {
				this.manualActivityError = 'Activity not found in Redtail. Please check the ID and try again.';
			}
		} catch (error: any) {
			this.manualActivityError = error?.message || 'Failed to lookup activity. Please try again.';
		} finally {
			this.loadingManualActivity = false;
		}
	}


}

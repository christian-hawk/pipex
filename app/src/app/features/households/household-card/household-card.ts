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


}

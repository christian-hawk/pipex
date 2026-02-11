import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { SharedModule } from '@app/shared/shared.module';
import { SearchBox } from '../search-box/search-box';
import { HouseholdService } from '../household.service';
import { HouseholdApi } from '../household.api';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { iHousehold } from '../household.interface';
import { HouseholdCard } from "../household-card/household-card";

@Component({
	selector: 'app-search-home',
	imports: [
		SharedModule,
		SearchBox,
		HouseholdCard,
	],
	providers: [
		HouseholdService, HouseholdApi,
	],
	templateUrl: './search-home.html',
	styleUrl: './search-home.scss',
})
export class SearchHome extends BaseAppComponent implements OnInit {
	public household?: iHousehold;

	constructor(
		private householdService: HouseholdService,
		private router: Router,
	) {
		super();
	}

	ngOnInit(): void {
	}

	public search(query: string) {
		this.setLoading(true);
		this.household = undefined;
		this.householdService.searchByEmail(query)
			.subscribe({
				next: (h: iHousehold | null) => {
					if (h) {
						this.household = h;
					} else {
						console.warn('No households found for:', query);
					}
					window.setTimeout(() => this.setLoading(false), 500);
				},
				error: (err: any) => {
					console.error(err);
					this.setLoading(false);
				},
				complete: () => this.setLoading(false),
			});
	}

	public onCreateCompass(activityId: string) {
		// Navigate to compass generation with household and activity info
		if (this.household) {
			// Store household data for compass generation
			localStorage.setItem('selectedHousehold', JSON.stringify(this.household));
			localStorage.setItem('selectedActivityId', activityId);
			
			// Navigate to compass generation page
			this.router.navigate(['/app/compass/new'], {
				queryParams: {
					householdId: this.household.household_id,
					activityId: activityId
				}
			});
		}
	}

}

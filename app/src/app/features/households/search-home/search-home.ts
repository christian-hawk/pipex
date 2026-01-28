import { Component, OnInit } from '@angular/core';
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
	) {
		super();
	}

	ngOnInit(): void {
		this.household = this.householdService.getRandomHousehold();
		this.refresh();
	}

}

import { Component, EventEmitter, Output } from '@angular/core';
import { ClientDetails } from '@app/features/clients/client-details/client-details';
import { ClientSelector } from '@app/features/clients/client-selector/client-selector';
import { iClient } from '@app/features/clients/client.interface';
import { HouseholdCard } from '@app/features/households/household-card/household-card';
import { HouseholdApi } from '@app/features/households/household.api';
import { iHousehold } from '@app/features/households/household.interface';
import { HouseholdService } from '@app/features/households/household.service';
import { SearchBox } from '@app/features/households/search-box/search-box';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-new-compass-step-1',
	imports: [
		SharedModule,
		ClientDetails,
		ClientSelector,
		SearchBox,
		HouseholdCard,
	],
	providers: [
		HouseholdService, HouseholdApi,
	],
	templateUrl: './new-compass-step-1.html',
	styleUrl: './new-compass-step-1.scss',
})
export class NewCompassStep1 extends BaseAppComponent {
	public client?: iClient;
	public household?: iHousehold;
	@Output() clientSelected: EventEmitter<iClient> = new EventEmitter<iClient>();
	@Output() householdSelected: EventEmitter<iHousehold> = new EventEmitter<iHousehold>();

	constructor (
		private householdService: HouseholdService,
	) { super(); }

	public selectedClient(c: iClient) {
		this.client = c;
		this.clientSelected.emit(c);
	}

	public search(query: string) {
		this.setLoading(true);
		this.householdService.searchByEmail(query)
			.subscribe({
				next: (h: iHousehold) => {
					this.household = h;
					this.setLoading(false);
					this.householdSelected.emit(h);
				},
				error: (err: any) => console.error(err),
				complete: () => this.setLoading(false),
			});
	}

}

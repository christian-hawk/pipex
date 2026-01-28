import { Component, Input } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { iHousehold } from '../household.interface';

@Component({
	selector: 'app-household-card',
	imports: [
		SharedModule,
	],
	templateUrl: './household-card.html',
	styleUrl: './household-card.scss',
})
export class HouseholdCard {
	@Input() household?: iHousehold;
}

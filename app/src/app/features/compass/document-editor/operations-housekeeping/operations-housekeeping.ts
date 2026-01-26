import { Component, Input } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-operations-housekeeping',
	imports: [
		SharedModule,
	],
	templateUrl: './operations-housekeeping.html',
	styleUrl: './operations-housekeeping.scss',
})
export class OperationsHousekeeping {
	@Input() collapsed: boolean = true;

}

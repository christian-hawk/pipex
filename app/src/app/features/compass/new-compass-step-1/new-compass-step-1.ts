import { Component, EventEmitter, Output } from '@angular/core';
import { ClientDetails } from '@app/features/clients/client-details/client-details';
import { ClientSelector } from '@app/features/clients/client-selector/client-selector';
import { iClient } from '@app/features/clients/client.interface';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-new-compass-step-1',
	imports: [
		SharedModule,
		ClientSelector,
		ClientDetails,
	],
	templateUrl: './new-compass-step-1.html',
	styleUrl: './new-compass-step-1.scss',
})
export class NewCompassStep1 extends BaseAppComponent {
	@Output() clientSelected: EventEmitter<iClient> = new EventEmitter<iClient>();

	public client?: iClient;

	public selectedClient(c: iClient) {
		this.client = c;
		this.clientSelected.emit(c);
	}

}

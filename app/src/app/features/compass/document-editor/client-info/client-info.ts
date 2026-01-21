import { Component, Input } from '@angular/core';
import { iClient } from '@app/features/clients/client.interface';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-client-info',
	imports: [
		SharedModule,
	],
	templateUrl: './client-info.html',
	styleUrl: './client-info.scss',
})
export class ClientInfo extends BaseAppComponent {
	@Input({ required: true }) client!: iClient;

	constructor (

	) { super(); }

}

import { Component, OnInit } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

import { ClientsService } from '../clients.service';
import { ClientsApi } from '../clients.api';
import { iClient } from '../client.interface';

@Component({
	selector: 'app-client-view',
	imports: [
		SharedModule,
	],
	providers: [
		ClientsService, ClientsApi,
	],
	templateUrl: './client-view.html',
	styleUrl: './client-view.scss',
})
export class ClientView extends BaseAppComponent implements OnInit {
	public client?: iClient;

	constructor(
		private service: ClientsService,
	) { super(); }

	ngOnInit(): void {
		this.client = this.service.getRandomClient();
	}

	


}

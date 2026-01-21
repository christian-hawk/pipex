import { Component, OnInit, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { ClientsService } from '../clients.service';
import { ClientsApi } from '../clients.api';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { iClient } from '../client.interface';
import { ClientRow } from '../client-row/client-row';

@Component({
	selector: 'app-client-selector',
	imports: [
		SharedModule,
		ClientRow,
	],
	providers: [
		ClientsService,
		ClientsApi,
	],
	templateUrl: './client-selector.html',
	styleUrl: './client-selector.scss',
})
export class ClientSelector extends BaseAppComponent implements OnInit {
	@Output() clientSelected = new EventEmitter<iClient>();
	public list: iClient[] = [];

	constructor(
		private service: ClientsService,
	) { super(); }

	ngOnInit(): void {
		this.setLoading(true);
		this.service.getClients()
			.subscribe({
				next: (rs) => {
					this.list = rs;
					this.setLoading(false);
				},
				error: (err) => console.error(err),
			});
	}

	onClientClick(client: iClient) {
		this.clientSelected.emit(client);
	}

}

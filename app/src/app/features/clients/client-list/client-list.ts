import { Component, EventEmitter, OnInit, Output, ViewEncapsulation } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

import { CardModule } from 'primeng/card';
import { TableModule } from 'primeng/table';

import { ClientsService } from '../clients.service';
import { ClientsApi } from '../clients.api';
import { iClient } from '../client.interface';
import { Router } from '@angular/router';

@Component({
	selector: 'app-client-list',
	imports: [
		SharedModule,
		CardModule,
		TableModule,
	],
	providers: [
		ClientsService, ClientsApi,
	],
	templateUrl: './client-list.html',
	styleUrl: './client-list.scss',
	encapsulation: ViewEncapsulation.None,
})
export class ClientList extends BaseAppComponent implements OnInit {
	@Output() listLoaded: EventEmitter<{ qtt?: number, total_amount?: number }> = new EventEmitter();
	@Output() onClick: EventEmitter<iClient> = new EventEmitter<iClient>();
	public list: iClient[] = [];

	constructor (
		private router: Router,
		private service: ClientsService,
	) { super(); }

	ngOnInit(): void {
		this.loadClients();
	}

	public loadClients() {
		this.setLoading(true);
		this.service.getClients()
			.subscribe({
				next: (rs) => {
					console.log("list" , rs);
					this.list = rs;
					this.setLoading(false);
					this.emitClientData();
				},
				error: (err) => console.error(err),
				complete: () => this.setLoading(false),
			});
	}

	public viewClient(c: iClient) {
		this.router.navigate(["app", "clients", "view", c.id]);
	}

	public emitClientData() {
		const total_amount = this.list.reduce((acc, client) => acc + (client.AUM || 0), 0);
		this.listLoaded.emit({ qtt: this.list.length, total_amount: total_amount });
	}

	public onClientSelected(client: iClient) {
		this.onClick.emit(client);
	}


}

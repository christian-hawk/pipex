import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { iClient } from '@app/features/clients/client.interface';
import { ClientsApi } from '@app/features/clients/clients.api';
import { ClientsService } from '@app/features/clients/clients.service';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { SyncCard, SyncCardData } from './sync-card.component';

@Component({
	selector: 'app-new-compass-step-2',
	imports: [
		SharedModule,
		SyncCard,
	],
	providers: [
		ClientsService, ClientsApi,
	],
	templateUrl: './new-compass-step-2.html',
	styleUrl: './new-compass-step-2.scss',
})
export class NewCompassStep2 extends BaseAppComponent implements OnInit {
	@Input() client?: iClient;
	@Output() ready: EventEmitter<boolean> = new EventEmitter<boolean>();
	public syncCards: SyncCardData[] = [
		{
			type: "redtail",
			status: "Synced",
			last_sync: "Dec 15, 2024",
			records: 42,
		},
		{
			type: "orion",
			status: "Synced",
			last_sync: "Dec 15, 2024",
			records: 42,
		},
		{
			type: "schwab",
			status: "Synced",
			last_sync: "Dec 15, 2024",
			records: 42,
		},
	]

	constructor (
		private service: ClientsService,
	) { super(); }

	ngOnInit(): void {
		this.client = this.service.getRandomClient();
		this.ready.emit(true);
		this.refresh();
	}

	public refreshSources () {
		
	}

}

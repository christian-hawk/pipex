import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { iClient } from '@app/features/clients/client.interface';
import { ClientsApi } from '@app/features/clients/clients.api';
import { ClientsService } from '@app/features/clients/clients.service';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { SyncCard, SyncCardData } from './sync-card.component';
import { iCompass } from '../compass.interface';
import { CompassApi } from '../compass.api';
import { CompassService } from '../compass.service';
import { Toaster } from '@app/services/toaster/toaster.service';

@Component({
	selector: 'app-new-compass-step-2',
	imports: [
		SharedModule,
		SyncCard,
	],
	providers: [
		CompassApi, CompassService,
	],
	templateUrl: './new-compass-step-2.html',
	styleUrl: './new-compass-step-2.scss',
})
export class NewCompassStep2 extends BaseAppComponent implements OnInit {
	@Input() meetingId?: string = "550e8400-e29b-41d4-a716-446655440000";
	@Output() ready: EventEmitter<boolean> = new EventEmitter<boolean>();
	@Output() onCompassCreated: EventEmitter<iCompass> = new EventEmitter<iCompass>();

	public syncCards: SyncCardData[] = [
		{
			type: "redtail",
			status: "Loading...",
		},
		{
			type: "orion",
			status: "Loading...",
		},
		{
			type: "schwab",
			status: "Loading...",
		},
	];

	constructor(
		private service: CompassService,
		private toaster: Toaster,
	) { super(); }

	ngOnInit(): void {
		// this.createCompass();
		this.load();
	}

	private load(): void {
		this.setLoading(true);
		Promise.all([
			this.refreshSources(),
			this.createCompass(),
		]).then(() => {
			this.setLoading(false);
		});
	}

	public setSync() {
		const now = new Date();
		this.syncCards = this.syncCards.map((card) => {
			return {
				...card,
				status: "Synced",
				last_sync: now,
			};
		});
	}
	public setFailedSync() {
		this.syncCards = this.syncCards.map((card) => {
			return {
				...card,
				status: "Failed",
			};
		});
	}

	// meeting 2026-02-02: we decide to remove the refreshSource button and use step2 as a loading for the "creating compass" API
	public refreshSources(): Promise<void> {
		return new Promise<void>((resolve, reject) => {
			setTimeout(resolve, 2000);
		});
	}

	public createCompass(): Promise<void> {
		return this.service.createCompass(this.meetingId!)
			.then((rs) => {
				console.log("rs ", rs);
				this.onCompassCreated.emit(rs);
				this.setSync();
			})
			.catch((err) => {
				this.setFailedSync();
				this.toaster.error("Error creating compass!");
				console.error(err);
			});

	}

}

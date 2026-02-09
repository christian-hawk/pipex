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
	@Input() meetingId?: string;
	@Input() clientEmail?: string;
	@Input() clientId?: string;
	@Input() orionKey?: string;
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
		private compassApi: CompassApi,
	) { super(); }

	ngOnInit(): void {
		// this.createCompass();
		this.load();
	}

	private async load(): Promise<void> {
		this.setLoading(true);
		
		// Check if compass already exists for this activity
		const existingCompass = await this.checkExistingCompass();
		if (existingCompass && !existingCompass.error) {
			// Compass already exists, emit it and let the parent navigate to document editor
			console.log("Found existing compass:", existingCompass);
			this.onCompassCreated.emit(existingCompass);
			this.setSync();
			this.setLoading(false);
			return;
		}
		
		// No existing compass, create a new one
		Promise.all([
			this.refreshSources(),
			this.createCompass(),
		]).then(() => {
			this.setLoading(false);
		});
	}
	
	private checkExistingCompass(): Promise<any> {
		if (!this.meetingId) {
			return Promise.resolve(null);
		}

		return new Promise((resolve) => {
			this.compassApi.getCompassByActivity(this.meetingId!).subscribe({
				next: (data) => resolve(data),
				error: (error) => {
					console.error("Error checking for existing compass:", error);
					resolve(null);
				}
			});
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

	public async createCompass(): Promise<void> {
		try {
			// Generate a meeting ID if one wasn't provided
			if (!this.meetingId) {
				this.meetingId = crypto.randomUUID();
			}

			// Update status for each sync card as we progress
			this.updateSyncCardStatus('redtail', 'Syncing...', 'syncing');

			// Execute Step Functions with the provided parameters
			const result = await this.service.executeStepFunctions({
				client_email: this.clientEmail,
				client_id: this.clientId,
				orion_key: this.orionKey,
				meeting_id: this.meetingId
			});

			console.log("Step Functions result:", result);
			
			// Process the result and create compass document
			const compassData = this.processStepFunctionsResult(result);
			
			// Create the actual compass document
			const compass = await this.service.createCompass(this.meetingId!);
			
			// Merge the extracted data with the compass
			const mergedCompass = { ...compass, ...compassData };
			
			this.onCompassCreated.emit(mergedCompass);
			this.setSync();
		} catch (err) {
			this.setFailedSync();
			this.toaster.error("Error creating compass!");
			console.error(err);
		}
	}

	private processStepFunctionsResult(result: any): any {
		// Extract relevant data from Step Functions result
		if (!result) {
			return {};
		}

		// Get household data from localStorage for additional context
		const householdData = localStorage.getItem('selectedHousehold');
		let household = null;
		if (householdData) {
			household = JSON.parse(householdData);
		}

		// Map Step Functions data to compass interface structure
		const demographics = result.demographics || {};
		const portfolio = result.portfolio || {};
		const accounts = result.accounts || [];
		const metadata = result.metadata || {};
		
		// Build compass data structure matching iCompass interface
		const compassData = {
			household: {
				id: household?.household_id || metadata.execution_id,
				clients: [
					{
						id: household?.contact_id || '1',
						firstName: demographics.client_name?.split(' ')[0] || household?.client_names?.[0]?.split(' ')[0] || '',
						lastName: demographics.client_name?.split(' ').slice(1).join(' ') || household?.client_names?.[0]?.split(' ').slice(1).join(' ') || '',
						dateOfBirth: demographics.client_dob,
						age: this.calculateAge(demographics.client_dob),
						email: demographics.email || household?.email
					}
				],
				accounts: accounts.map((acc: any, index: number) => ({
					id: acc.account_id || `account-${index}`,
					name: acc.account_name || acc.name,
					balance: acc.balance || 0,
					allocation: {
						incomePercent: acc.allocation?.income || 0,
						growthPercent: acc.allocation?.growth || 0,
						reservePercent: acc.allocation?.reserve || 0
					}
				})),
				estatePlan: {
					powerOfAttorney: {
						hasFinancialPOA: !!demographics.poa_financial,
						status: demographics.poa_financial ? 'active' : 'pending'
					},
					trustedContacts: demographics.trusted_contact ? [{
						name: demographics.trusted_contact
					}] : []
				},
				netWorth: {
					amount: portfolio.total_assets || household?.net_worth || 0,
					asOfDate: new Date().toISOString()
				},
				riskProfile: portfolio.risk_tolerance || 'moderate',
				primaryResidenceValue: portfolio.primary_residence_value || 0,
				taxAndAccountingNotes: demographics.notes || ''
			},
			meeting: {
				id: this.meetingId,
				date: new Date().toISOString(),
				attendees: household?.advisor ? [{ displayName: household.advisor }] : [],
				preparedBy: [{ displayName: household?.advisor || 'TeammateAI' }]
			},
			status: 'draft',
			createdAt: new Date().toISOString(),
			updatedAt: new Date().toISOString()
		};

		// Add spouse if present
		if (demographics.spouse_name) {
			compassData.household.clients.push({
				id: '2',
				firstName: demographics.spouse_name.split(' ')[0] || '',
				lastName: demographics.spouse_name.split(' ').slice(1).join(' ') || '',
				dateOfBirth: demographics.spouse_dob,
				age: this.calculateAge(demographics.spouse_dob),
				email: null
			});
		}

		return compassData;
	}

	private calculateAge(dob: string | null): number | undefined {
		if (!dob) return undefined;
		const birthDate = new Date(dob);
		const today = new Date();
		let age = today.getFullYear() - birthDate.getFullYear();
		const monthDiff = today.getMonth() - birthDate.getMonth();
		if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
			age--;
		}
		return age;
	}

	private updateSyncCardStatus(type: string, status: string, state?: 'syncing' | 'synced' | 'failed'): void {
		const cardIndex = this.syncCards.findIndex(card => card.type === type);
		if (cardIndex !== -1) {
			this.syncCards[cardIndex] = {
				...this.syncCards[cardIndex],
				status: status,
				state: state,
				last_sync: state === 'synced' ? new Date() : this.syncCards[cardIndex].last_sync
			};
		}
	}

}

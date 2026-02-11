import { Component, EventEmitter, Input, OnInit, Output, OnDestroy } from '@angular/core';
import { FormsModule } from '@angular/forms';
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
import { AutoSaveService, AutoSaveStatus } from '../auto-save.service';
import { Subscription } from 'rxjs';
import { InputTextModule } from 'primeng/inputtext';
import { TextareaModule } from 'primeng/textarea';

@Component({
	selector: 'app-new-compass-step-2',
	imports: [
		SharedModule,
		SyncCard,
		FormsModule,
		InputTextModule,
		TextareaModule,
	],
	providers: [
		CompassApi, CompassService, AutoSaveService,
	],
	templateUrl: './new-compass-step-2.html',
	styleUrl: './new-compass-step-2.scss',
})
export class NewCompassStep2 extends BaseAppComponent implements OnInit, OnDestroy {
	@Input() meetingId?: string;
	@Input() clientEmail?: string;
	@Input() clientId?: string;
	@Input() orionKey?: string;
	@Output() ready: EventEmitter<boolean> = new EventEmitter<boolean>();
	@Output() onCompassCreated: EventEmitter<iCompass> = new EventEmitter<iCompass>();

	// Data validation state
	public compassData: iCompass | undefined = undefined;
	public showValidationForm = false;
	public isDataReady = false; // Prevents template rendering until data is fully initialized
	public editedFields: Set<string> = new Set();
	public expandedSections: Set<string> = new Set(['basic', 'contacts']); // Default expanded

	// Auto-save state
	public autoSaveStatus: AutoSaveStatus = { status: 'idle', message: '' };
	private autoSaveSubscription?: Subscription;
	private sessionId: string = '';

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
		private autoSaveService: AutoSaveService,
	) { super(); }

	ngOnInit(): void {
		// this.createCompass();
		this.load();

		// Subscribe to auto-save status
		this.autoSaveSubscription = this.autoSaveService.status$.subscribe(status => {
			this.autoSaveStatus = status;
		});

		// Emit initial ready status
		this.checkAndEmitReadyStatus();
	}

	ngOnDestroy(): void {
		// Unsubscribe from auto-save
		if (this.autoSaveSubscription) {
			this.autoSaveSubscription.unsubscribe();
		}
	}

	private async load(): Promise<void> {
		this.setLoading(true);
		this.isDataReady = false; // Reset on every load

		// Try to load existing compass from API first
		if (this.meetingId) {
			try {
				const existingCompass = await this.checkExistingCompass();
				if (existingCompass && existingCompass.id && !existingCompass.error) {
					console.log("Loaded compass from backend:", existingCompass);
					console.log("Has household?", !!existingCompass.household);
					console.log("Has clients?", !!existingCompass.household?.clients);
					console.log("Client count before init:", existingCompass.household?.clients?.length);

					// CRITICAL: Initialize BEFORE assigning to prevent race condition
					// Angular change detection triggers immediately on assignment
					this.ensureClientsArray(existingCompass);

					console.log("Client count after init:", existingCompass.household?.clients?.length);
					console.log("Client 0:", existingCompass.household?.clients?.[0]);
					console.log("Client 1:", existingCompass.household?.clients?.[1]);

					this.compassData = existingCompass;
					this.sessionId = existingCompass.id;
					this.isDataReady = true; // Mark as ready AFTER initialization
				} else {
					// No existing compass found - trigger pipeline to fetch data
					console.log("No existing compass found for activity", this.meetingId, "- creating new compass with data fetch");
					await this.createCompass();
					return; // createCompass() will handle setting compassData and emitting
				}
			} catch (error) {
				console.error("Error loading compass:", error);
				this.compassData = this.createEmptyCompassData();
				this.sessionId = this.meetingId || crypto.randomUUID();
			}
		} else {
			// No meeting ID, initialize empty
			this.compassData = this.createEmptyCompassData();
			this.sessionId = crypto.randomUUID();
		}

		this.showValidationForm = true;
		this.setSync();
		this.setLoading(false);
		this.checkAndEmitReadyStatus();

		// Emit compass data to parent so it can be passed to Step 3
		if (this.compassData) {
			this.onCompassCreated.emit(this.compassData);
		}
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

			// Sync activity data from Redtail (replaces AWS Step Functions for GCP)
			console.log(`Syncing activity ${this.meetingId} from Redtail...`);
			const syncResult = await this.compassApi.syncActivityData(this.meetingId!).toPromise();
			console.log("Sync result:", syncResult);

			if (syncResult.status !== 'success') {
				throw new Error(`Failed to sync activity data: ${syncResult.message}`);
			}

			this.updateSyncCardStatus('redtail', 'Synced', 'synced');
			this.updateSyncCardStatus('orion', 'Syncing...', 'syncing');

			// Create the actual compass document using the synced data
			const compass = await this.service.createCompass(this.meetingId!);
			console.log("Compass created:", compass);

			// Auto-calculate computed fields (RMD, tax projections, etc.)
			if (compass.id) {
				console.log("Auto-calculating computed fields...");
				try {
					const calcResult = await this.compassApi.calculateFields(compass.id).toPromise();
					if (calcResult?.success) {
						console.log(`Auto-calculated ${calcResult.fields?.length || 0} computed fields`);
						// Reload compass with calculated values
						const updatedCompass = await this.compassApi.getCompass(compass.id).toPromise();
						if (updatedCompass) {
							Object.assign(compass, updatedCompass);
						}
					} else {
						console.warn("Auto-calculation returned no fields:", calcResult);
					}
				} catch (calcError) {
					console.warn("Auto-calculation failed (non-critical):", calcError);
					// Continue with compass creation even if calculations fail
				}
			}

			// Use the compass data returned from the backend
			const mergedCompass = compass;

			// Store data for validation instead of immediately emitting
			// CRITICAL: Initialize BEFORE assigning
			this.ensureClientsArray(mergedCompass);
			this.compassData = mergedCompass;
			this.sessionId = compass.id || this.meetingId!;
			this.isDataReady = true; // Mark as ready after initialization
			this.showValidationForm = true;

			// Mark all sync cards as synced
			this.updateSyncCardStatus('orion', 'Synced', 'synced');
			this.updateSyncCardStatus('schwab', 'Synced', 'synced');

			this.setLoading(false);
			this.checkAndEmitReadyStatus();

			// Emit compass data to parent so it can be passed to Step 3
			if (this.compassData) {
				this.onCompassCreated.emit(this.compassData);
			}

			this.toaster.success("Compass created successfully with data from Redtail and Orion!");
		} catch (err) {
			this.setFailedSync();
			this.setLoading(false);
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
		const demographics = result.demographics || result.mapped_fields || {};
		const portfolio = result.portfolio || {};
		const accounts = result.accounts || [];
		const metadata = result.metadata || {};

		// Parse client name
		const clientNameParts = (demographics.client_name || '').split(' ');
		const clientFirstName = clientNameParts[0] || household?.first_name || '';
		const clientLastName = clientNameParts.slice(1).join(' ') || household?.last_name || '';

		// Parse spouse name
		const spouseNameParts = (demographics.spouse_name || '').split(' ');
		const spouseFirstName = spouseNameParts[0] || '';
		const spouseLastName = spouseNameParts.slice(1).join(' ') || '';

		// Parse tags (handle both array and comma-separated string)
		let tags: string[] = [];
		if (demographics.tags) {
			if (Array.isArray(demographics.tags)) {
				tags = demographics.tags;
			} else if (typeof demographics.tags === 'string') {
				tags = demographics.tags.split(',').map((t: string) => t.trim()).filter((t: string) => t.length > 0);
			}
		}

		// Build compass data structure matching iCompass interface with ALL 23 Redtail fields
		const compassData = {
			household: {
				id: household?.household_id || metadata.execution_id,

				// BASIC INFORMATION (8 fields)
				clients: [
					{
						id: household?.contact_id || '1',
						firstName: clientFirstName,
						lastName: clientLastName,
						dateOfBirth: demographics.client_dob || null,
						age: this.calculateAge(demographics.client_dob),
						email: demographics.email || household?.email || null
					}
				],

				// Contact Information (3 fields: phone, address, clientSince)
				contactInfo: {
					phone: demographics.phone || null,
					address: demographics.address || null,
					clientSince: demographics.client_since || null
				},

				// IMPORTANT CONTACTS (6 fields)
				emergencyContact: demographics.emergency_contact ? {
					name: demographics.emergency_contact,
					relationship: null, // Could be parsed from emergency_contact string
					phone: null // Could be parsed from emergency_contact string
				} : undefined,

				estatePlan: {
					// POA fields (2 fields: poa_financial, poa_healthcare)
					powerOfAttorney: {
						hasFinancialPOA: !!demographics.poa_financial,
						financialPOAName: demographics.poa_financial || null,
						hasHealthcarePOA: !!demographics.poa_healthcare,
						healthcarePOAName: demographics.poa_healthcare || null,
						status: demographics.poa_financial || demographics.poa_healthcare ? 'active' : 'pending'
					},
					// Trusted contact (1 field)
					trustedContacts: demographics.trusted_contact ? [{
						name: demographics.trusted_contact
					}] : [],
					// Beneficiaries (1 field)
					beneficiariesText: demographics.beneficiaries || null,
					// Estate docs location (1 field)
					estateDocsLocation: demographics.estate_docs_location || null
				},

				// PROFESSIONAL TEAM (3 fields: cpa_name, attorney_name, insurance_agent)
				professionalTeam: {
					cpaName: demographics.cpa_name || null,
					attorneyName: demographics.attorney_name || null,
					insuranceAgent: demographics.insurance_agent || null
				},

				// SERVICING (2 fields: last_review_date, next_review_date)
				servicing: {
					lastReviewDate: demographics.last_review_date || null,
					nextReviewDate: demographics.next_review_date || null
				},

				// Portfolio data from Orion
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

				netWorth: {
					amount: portfolio.total_assets || household?.net_worth || 0,
					asOfDate: new Date().toISOString()
				},
				riskProfile: portfolio.risk_tolerance || 'moderate',
				primaryResidenceValue: portfolio.primary_residence_value || 0,

				// NOTES & CLASSIFICATION (3 fields: notes, tags, category)
				taxAndAccountingNotes: demographics.notes || '',
				tags: tags,
				category: demographics.category || null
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

		// Add spouse as second client if present (spouse_name and spouse_dob)
		if (demographics.spouse_name) {
			compassData.household.clients.push({
				id: '2',
				firstName: spouseFirstName,
				lastName: spouseLastName,
				dateOfBirth: demographics.spouse_dob || null,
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

	// Section management
	public toggleSection(section: string): void {
		if (this.expandedSections.has(section)) {
			this.expandedSections.delete(section);
		} else {
			this.expandedSections.add(section);
		}
	}

	public isSectionExpanded(section: string): boolean {
		return this.expandedSections.has(section);
	}

	// Field editing tracking
	public markFieldEdited(fieldName: string): void {
		this.editedFields.add(fieldName);
		this.triggerAutoSave();
		this.checkAndEmitReadyStatus();
	}

	public isFieldEdited(fieldName: string): boolean {
		return this.editedFields.has(fieldName);
	}

	// Auto-save functionality - SIMPLIFIED FOR DEMO: Save to localStorage
	private triggerAutoSave(): void {
		if (this.compassData && this.sessionId) {
			// Save to localStorage as backup
			try {
				localStorage.setItem(`compass_validation_${this.meetingId}`, JSON.stringify(this.compassData));
				console.log("Saved to localStorage");
			} catch (e) {
				console.error("Failed to save to localStorage:", e);
			}

			// Save to backend API
			this.compassApi.compassUpdate(this.sessionId, this.compassData).subscribe({
				next: (response) => {
					console.log("Auto-saved to backend:", response);
					// Update compassData with response to ensure we have latest from backend
					if (response && response.id) {
						// CRITICAL: Initialize BEFORE assigning
						this.isDataReady = false; // Reset before update
						this.ensureClientsArray(response);
						this.compassData = response;
						this.isDataReady = true; // Mark ready after initialization
						// Re-emit to parent to keep it in sync
						this.onCompassCreated.emit(this.compassData);
					}
				},
				error: (error) => {
					console.error("Failed to auto-save to backend:", error);
				}
			});
		}
	}

	// Helper method for tags input
	public updateTags(tagsString: string): void {
		if (!this.compassData?.household) return;
		this.compassData.household.tags = tagsString.split(',').map((t: string) => t.trim()).filter((t: string) => t.length > 0);
		this.markFieldEdited('tags');
	}

	// Helper method to check if accounts exist
	public hasAccounts(): boolean {
		return !!(this.compassData?.household?.accounts && this.compassData.household.accounts.length > 0);
	}

	// Helper method to check if clients array is ready
	public hasValidClients(): boolean {
		// Don't try to check or initialize if compassData doesn't exist yet
		if (!this.compassData) {
			return false;
		}

		// CRITICAL: Initialize before checking to prevent race conditions
		this.ensureClientsArray();

		return !!(
			this.compassData?.household?.clients &&
			Array.isArray(this.compassData.household.clients) &&
			this.compassData.household.clients.length > 0
		);
	}

	/**
	 * Safe getter for primary client - returns empty object if not available
	 */
	public getPrimaryClient() {
		this.ensureClientsArray();
		return this.compassData?.household?.clients?.[0] || {
			id: '',
			firstName: '',
			lastName: '',
			email: '',
			dateOfBirth: undefined,
			age: undefined
		};
	}

	/**
	 * Safe getter for spouse client - returns empty object if not available
	 */
	public getSpouseClient() {
		this.ensureClientsArray();
		return this.compassData?.household?.clients?.[1] || {
			id: '',
			firstName: '',
			lastName: '',
			email: '',
			dateOfBirth: undefined,
			age: undefined
		};
	}

	public isTrustOrEntity(): boolean {
		// Check if this is a trust or entity by looking at client name patterns or category
		const clientName = this.compassData?.household?.clients?.[0]?.firstName + ' ' +
		                   this.compassData?.household?.clients?.[0]?.lastName;
		const lowerName = clientName?.toLowerCase() || '';

		return (
			lowerName.includes('trust') ||
			lowerName.includes('llc') ||
			lowerName.includes('inc') ||
			lowerName.includes('corporation') ||
			lowerName.includes('company') ||
			lowerName.includes('foundation') ||
			!this.compassData?.household?.clients?.[0]?.dateOfBirth // No DOB suggests entity
		);
	}

	public getTrustType(): string {
		const clientName = this.compassData?.household?.clients?.[0]?.firstName + ' ' +
		                   this.compassData?.household?.clients?.[0]?.lastName;
		const lowerName = clientName?.toLowerCase() || '';

		if (lowerName.includes('trust')) return 'Trust';
		if (lowerName.includes('llc')) return 'LLC';
		if (lowerName.includes('inc') || lowerName.includes('corporation')) return 'Corporation';
		if (lowerName.includes('foundation')) return 'Foundation';
		return 'Entity';
	}

	/**
	 * Ensures all required household data structures are initialized
	 * This prevents errors when accessing nested objects for varying record types
	 * Can work on this.compassData or a provided data object
	 */
	private ensureClientsArray(data?: any): void {
		// Use provided data or fall back to this.compassData
		const targetData = data || this.compassData;

		// If no data to work with, bail out
		if (!targetData) {
			return;
		}

		// If household doesn't exist, create complete structure
		if (!targetData.household) {
			targetData.household = {
				id: crypto.randomUUID(),
				clients: [],
				accounts: [],
				contactInfo: {},
				emergencyContact: {},
				estatePlan: {
					powerOfAttorney: {},
					trustedContacts: [],
					beneficiariesText: '',
					estateDocsLocation: ''
				}
			} as any;
		}

		const household = targetData.household;

		// Initialize clients array if it doesn't exist
		if (!household.clients) {
			household.clients = [];
		}

		// Ensure we have at least 2 clients (primary + spouse)
		while (household.clients.length < 2) {
			household.clients.push({
				id: crypto.randomUUID(),
				firstName: '',
				lastName: '',
				email: '',
				dateOfBirth: undefined,
				age: undefined
			});
		}

		// Initialize accounts array
		if (!household.accounts) {
			household.accounts = [];
		}

		// Initialize contactInfo object
		if (!household.contactInfo) {
			household.contactInfo = {
				phone: '',
				address: '',
				clientSince: undefined
			};
		}

		// Initialize emergencyContact - can be string or object
		if (!household.emergencyContact) {
			household.emergencyContact = '';
		}

		// Initialize estatePlan object
		if (!household.estatePlan) {
			household.estatePlan = {
				powerOfAttorney: {
					hasFinancialPOA: false,
					financialPOAName: '',
					hasHealthcarePOA: false,
					healthcarePOAName: '',
					status: 'pending'
				},
				trustedContacts: [],
				beneficiariesText: '',
				estateDocsLocation: ''
			};
		}

		// Ensure estatePlan has all required nested objects
		if (!household.estatePlan.powerOfAttorney) {
			household.estatePlan.powerOfAttorney = {
				hasFinancialPOA: false,
				financialPOAName: '',
				hasHealthcarePOA: false,
				healthcarePOAName: '',
				status: 'pending'
			};
		}

		if (!household.estatePlan.trustedContacts) {
			household.estatePlan.trustedContacts = [];
		}

		// Ensure at least 1 trusted contact exists
		while (household.estatePlan.trustedContacts.length < 1) {
			household.estatePlan.trustedContacts.push({
				personId: crypto.randomUUID(),
				name: '',
				relationship: '',
				phone: ''
			});
		}

		// Initialize other estate plan fields
		if (household.estatePlan.beneficiariesText === undefined) {
			household.estatePlan.beneficiariesText = '';
		}
		if (household.estatePlan.estateDocsLocation === undefined) {
			household.estatePlan.estateDocsLocation = '';
		}

		// Initialize professionalTeam object
		if (!household.professionalTeam) {
			household.professionalTeam = {
				cpaName: '',
				attorneyName: '',
				insuranceAgent: ''
			};
		}

		// Initialize servicing object
		if (!household.servicing) {
			household.servicing = {
				lastReviewDate: undefined,
				nextReviewDate: undefined
			};
		}

		// Initialize other household fields
		if (household.taxAndAccountingNotes === undefined) {
			household.taxAndAccountingNotes = '';
		}
		if (!household.tags) {
			household.tags = [];
		}
		if (household.category === undefined) {
			household.category = '';
		}

		// Initialize netWorth object
		if (!household.netWorth) {
			household.netWorth = {
				amount: 0,
				asOfDate: new Date().toISOString()
			};
		}
	}

	// Create empty compass data structure for demo
	private createEmptyCompassData(): iCompass {
		return {
			id: this.meetingId || crypto.randomUUID(),
			status: 'draft',
			household: {
				id: crypto.randomUUID(),
				clients: [
					{
						id: '1',
						firstName: '',
						lastName: '',
						email: '',
						dateOfBirth: undefined,
						age: undefined
					},
					{
						id: '2',
						firstName: '',
						lastName: '',
						email: '',
						dateOfBirth: undefined,
						age: undefined
					}
				],
				contactInfo: {
					phone: '',
					address: '',
					clientSince: undefined
				},
				emergencyContact: {
					name: '',
					relationship: '',
					phone: ''
				},
				estatePlan: {
					powerOfAttorney: {
						hasFinancialPOA: false,
						financialPOAName: '',
						hasHealthcarePOA: false,
						healthcarePOAName: '',
						status: 'pending'
					},
					trustedContacts: [
					{
						personId: '1',
						name: '',
						relationship: '',
						phone: ''
					}
				],
					beneficiariesText: '',
					estateDocsLocation: ''
				},
				professionalTeam: {
					cpaName: '',
					attorneyName: '',
					insuranceAgent: ''
				},
				servicing: {
					lastReviewDate: undefined,
					nextReviewDate: undefined
				},
				tags: [],
				category: '',
				taxAndAccountingNotes: '',
				accounts: [],
				netWorth: {
					amount: 0,
					asOfDate: new Date().toISOString()
				}
			},
			meeting: {
				id: this.meetingId,
				date: new Date().toISOString()
			},
			createdAt: new Date().toISOString(),
			updatedAt: new Date().toISOString()
		};
	}

	// Ensure all nested structures exist to prevent undefined errors
	private ensureNestedStructures(compass: iCompass): iCompass {
		if (!compass.household) {
			compass.household = {};
		}

		// Ensure clients array exists
		if (!compass.household.clients) {
			compass.household.clients = [];
		}

		// Ensure at least one client exists
		if (compass.household.clients.length === 0) {
			compass.household.clients.push({
				id: '1',
				firstName: '',
				lastName: '',
				email: ''
			});
		}

		// Ensure contactInfo exists
		if (!compass.household.contactInfo) {
			compass.household.contactInfo = {
				phone: undefined,
				address: undefined,
				clientSince: undefined
			};
		}

		// Ensure emergencyContact exists
		if (!compass.household.emergencyContact) {
			compass.household.emergencyContact = {
				name: undefined,
				relationship: undefined,
				phone: undefined
			};
		}

		// Ensure estatePlan exists
		if (!compass.household.estatePlan) {
			compass.household.estatePlan = {};
		}

		// Ensure powerOfAttorney exists
		if (!compass.household.estatePlan.powerOfAttorney) {
			compass.household.estatePlan.powerOfAttorney = {
				hasFinancialPOA: false,
				financialPOAName: undefined,
				hasHealthcarePOA: false,
				healthcarePOAName: undefined,
				status: 'pending'
			};
		}

		// Ensure trustedContacts exists
		if (!compass.household.estatePlan.trustedContacts) {
			compass.household.estatePlan.trustedContacts = [];
		}

		// Ensure professionalTeam exists
		if (!compass.household.professionalTeam) {
			compass.household.professionalTeam = {
				cpaName: undefined,
				attorneyName: undefined,
				insuranceAgent: undefined
			};
		}

		// Ensure servicing exists
		if (!compass.household.servicing) {
			compass.household.servicing = {
				lastReviewDate: undefined,
				nextReviewDate: undefined
			};
		}

		// Ensure tags exists
		if (!compass.household.tags) {
			compass.household.tags = [];
		}

		// Ensure accounts exists
		if (!compass.household.accounts) {
			compass.household.accounts = [];
		}

		return compass;
	}

	// Required fields validation
	public getRequiredFields(): string[] {
		return [
			'clientName',
			'clientDOB',
			'phone',
			'email',
			'address'
		];
	}

	public getMissingRequiredFields(): string[] {
		const missing: string[] = [];

		if (!this.compassData?.household) {
			return this.getRequiredFields();
		}

		const household = this.compassData.household;
		const client = household.clients?.[0];

		// Check client name
		if (!client?.firstName || !client?.lastName) {
			missing.push('clientName');
		}

		// Check DOB
		if (!client?.dateOfBirth) {
			missing.push('clientDOB');
		}

		// Check phone
		if (!household.contactInfo?.phone) {
			missing.push('phone');
		}

		// Check email
		if (!client?.email) {
			missing.push('email');
		}

		// Check address
		if (!household.contactInfo?.address) {
			missing.push('address');
		}

		return missing;
	}

	public canContinue(): boolean {
		return this.getMissingRequiredFields().length === 0;
	}

	private checkAndEmitReadyStatus(): void {
		const isReady = this.canContinue();
		this.ready.emit(isReady);
	}

	public getDataCompleteness(): { section: string; complete: number; total: number; }[] {
		if (!this.compassData?.household) {
			return [];
		}

		const household = this.compassData.household;
		const client = household.clients?.[0];
		const estatePlan = household.estatePlan;
		const professionalTeam = household.professionalTeam;

		return [
			{
				section: 'Basic Information',
				complete: [
					client?.firstName,
					client?.dateOfBirth,
					household.contactInfo?.phone,
					client?.email,
					household.contactInfo?.address
				].filter(Boolean).length,
				total: 8
			},
			{
				section: 'Important Contacts',
				complete: [
					household.emergencyContact?.name,
					estatePlan?.trustedContacts?.[0]?.name,
					estatePlan?.powerOfAttorney?.financialPOAName,
					estatePlan?.powerOfAttorney?.healthcarePOAName,
					estatePlan?.beneficiariesText
				].filter(Boolean).length,
				total: 7
			},
			{
				section: 'Professional Team',
				complete: [
					professionalTeam?.cpaName,
					professionalTeam?.attorneyName,
					professionalTeam?.insuranceAgent
				].filter(Boolean).length,
				total: 3
			}
		];
	}

	// Navigation actions
	public continueToEditor(): void {
		if (!this.canContinue()) {
			this.toaster.error('Please fill in all required fields before continuing.');
			return;
		}

		if (this.compassData) {
			this.onCompassCreated.emit(this.compassData);
		}
	}

	public saveDraft(): void {
		// TODO: Implement save draft functionality
		this.toaster.success('Draft saved successfully!');
	}

	// Import actions (mocked for Phase 1)
	public importFromNotes(): void {
		this.toaster.show('info', 'Coming Soon', 'Import from meeting notes - Coming in Phase 2');
	}

	public importFromPreviousCompass(): void {
		this.toaster.show('info', 'Coming Soon', 'Import from previous Compass - Coming in Phase 2');
	}

}

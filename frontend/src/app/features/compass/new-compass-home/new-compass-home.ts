import { ChangeDetectionStrategy, Component, OnInit } from '@angular/core';
import { Router, ActivatedRoute } from '@angular/router';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { NewCompassSteps } from '../new-compass-steps/new-compass-steps';
import { iClient } from '@app/features/clients/client.interface';
import { NewCompassStep1 } from '../new-compass-step-1/new-compass-step-1';
import { NewCompassStep2 } from '../new-compass-step-2/new-compass-step-2';
import { NewCompassStep3 } from '../new-compass-step-3/new-compass-step-3';
import { NewCompassStep4 } from '../new-compass-step-4/new-compass-step-4';
import { NewCompassStepButtons } from '../new-compass-step-buttons/new-compass-step-buttons';
import { iCompass } from '../compass.interface';
import { ApiService } from '@app/services/api/api.service';
import { TopicGenerationService } from '../topic-generation.service';
import { CompassService } from '../compass.service';
import { CompassApi } from '../compass.api';

@Component({
	selector: 'app-new-compass-home',
	imports: [
		SharedModule,
		NewCompassSteps,
		NewCompassStep1,
		NewCompassStep2,
		NewCompassStep3,
		NewCompassStep4,
		NewCompassStepButtons,
	],
	providers: [
		ApiService,
		TopicGenerationService,
		CompassService,
		CompassApi,
	],
	templateUrl: './new-compass-home.html',
	styleUrl: './new-compass-home.scss',
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class NewCompassHome extends BaseAppComponent implements OnInit {
	public step: number = 0;
	public showNext: boolean = false;
	public showBack: boolean = false;
	public meetingId?: string;
	public compass?: iCompass;
	public householdId?: string;
	public activityId?: string;
	public clientEmail?: string;
	public isLoadingCompass: boolean = false;
	public step2Ready: boolean = false;

	constructor (
		public router: Router,
		private route: ActivatedRoute,
		private compassService: CompassService,
		private compassApi: CompassApi,
	) { super(); }

	ngOnInit(): void {
		// Get parameters from route
		this.route.queryParams.subscribe(params => {
			this.householdId = params['householdId'];
			this.activityId = params['activityId'];
			const compassId = params['compassId'];

			// Get household data from localStorage
			const householdData = localStorage.getItem('selectedHousehold');
			if (householdData) {
				const household = JSON.parse(householdData);
				this.clientEmail = household.servicing_advisor || household.email;
			}

			if (compassId) {
				// Explicit compass ID in URL — load it directly (e.g. page refresh)
				this.loadExistingCompass(compassId);
			} else if (this.activityId) {
				// New flow for a specific activity — clear any stale compass state
				localStorage.removeItem('currentCompassId');
				this.compass = undefined;
				this.checkAndLoadCompassForActivity(this.activityId);
			} else {
				// No activity or compass ID — check localStorage only as last resort
				const savedCompassId = localStorage.getItem('currentCompassId');
				if (savedCompassId) {
					this.loadExistingCompass(savedCompassId);
				} else {
					this.nextStep();
				}
			}
			this.refresh();
		});
	}

	public backToDashboard() {
		this.router.navigate(["app"]);
	}

	public onMeetingSelected(meetingId: string) {
		this.meetingId = meetingId;
		this.nextStep();
		this.showNext = false;
	}

	public onStep2Ready(isReady: boolean) {
		this.step2Ready = isReady;
		// Update showNext if we're currently on step 2
		if (this.step === 2) {
			this.showNext = isReady && (this.compass != null);
		}
		this.refresh();
	}

	public onCompassCreated(c: iCompass) {
		this.compass = c;
		this.showNext = this.step2Ready && (this.compass != null);

		// Save compass ID to localStorage and update URL
		if (this.compass && this.compass.id) {
			localStorage.setItem('currentCompassId', this.compass.id);

			// Update URL with compass ID without triggering navigation
			const queryParams = {
				householdId: this.householdId,
				activityId: this.activityId,
				compassId: this.compass.id
			};
			this.router.navigate([], {
				relativeTo: this.route,
				queryParams: queryParams,
				queryParamsHandling: 'merge',
				replaceUrl: true
			});
		}

		this.refresh();
	}

	public nextStep() {
		this.step++;
		this.showBack = true;
		
		// Hide navigation buttons on Step 4 (export page)
		if (this.step === 4) {
			this.showBack = false;
			this.showNext = false;
		}
		
		this.refresh();
	}
	public backStep() {
		this.step--;
		if (this.step === 1) {
			this.showBack = false;
			this.showNext = false;
		} else if (this.step === 3) {
			// Coming back from Step 4 to Step 3
			this.showBack = true;
			this.showNext = true;
		}
		this.refresh();
	}

	public goToStep(targetStep: number) {
		// Only allow navigation to steps we've already visited
		if (targetStep <= this.step) {
			this.step = targetStep;

			// Update navigation button visibility
			if (this.step === 1) {
				this.showBack = false;
				this.showNext = false;
			} else if (this.step === 2) {
				this.showBack = true;
				this.showNext = this.step2Ready && !!this.compass;
			} else if (this.step === 3) {
				this.showBack = true;
				this.showNext = true;
			} else if (this.step === 4) {
				this.showBack = false;
				this.showNext = false;
			}

			this.refresh();
		}
	}

	private checkAndLoadCompassForActivity(activityId: string): void {
		this.isLoadingCompass = true;
		this.compassApi.getCompassByActivity(activityId).subscribe({
			next: (data) => {
				if (data && data.id && !data.error) {
					this.compass = data;
					this.meetingId = activityId;
					localStorage.setItem('currentCompassId', data.id);
					this.loadExistingCompass(data.id);
				} else {
					this.meetingId = activityId;
					this.step = 2;
					this.showNext = false;
					this.isLoadingCompass = false;
					this.refresh();
				}
			},
			error: (error) => {
				console.error('Error checking for existing compass:', error);
				this.meetingId = activityId;
				this.step = 2;
				this.showNext = false;
				this.isLoadingCompass = false;
				this.refresh();
			}
		});
	}

	private loadExistingCompass(compassId: string): void {
		this.isLoadingCompass = true;
		this.compassService.getFromSession(compassId).subscribe({
			next: (compassData) => {
				if (compassData && compassData.id) {
					this.compass = compassData;
					this.meetingId = compassData.activity_id || compassData.meeting?.id || this.activityId;
					// Go directly to step 3 (editing)
					this.step = 3;
					this.showBack = true;
					this.showNext = true;
				} else {
					// If compass not found, clear localStorage and start fresh
					localStorage.removeItem('currentCompassId');
					if (this.activityId) {
						this.meetingId = this.activityId;
						this.step = 2;
					}
				}
				this.isLoadingCompass = false;
				this.refresh();
			},
			error: (err) => {
				console.error('Failed to load compass:', err);
				localStorage.removeItem('currentCompassId');
				this.isLoadingCompass = false;
				if (this.activityId) {
					this.meetingId = this.activityId;
					this.step = 2;
				}
				this.refresh();
			}
		});
	}

}

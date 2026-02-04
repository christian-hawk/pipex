import { ChangeDetectionStrategy, Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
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

	constructor (
		public router: Router,
	) { super(); }

	ngOnInit(): void {
		this.nextStep();
		this.refresh();
	}

	public backToDashboard() {
		this.router.navigate(["app"]);
	}

	public onMeetingSelected(meetingId: string) {
		this.meetingId = meetingId;
		this.nextStep();
		this.showNext = false;
	}
	public onCompassCreated(c: iCompass) {
		this.compass = c;
		this.showNext = (this.compass != null);
		this.refresh();
	}

	public nextStep() {
		this.step++;
		this.showBack = true;
		this.refresh();
	}
	public backStep() {
		this.step--;
		if (this.step === 1) {
			this.showBack = false;
			this.showNext = false;
		}
		this.refresh();
	}

}

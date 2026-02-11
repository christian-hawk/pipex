import { ChangeDetectionStrategy, Component, EventEmitter, Input, OnChanges, Output, SimpleChanges, ViewEncapsulation } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { StepperModule } from 'primeng/stepper';

@Component({
	selector: 'app-new-compass-steps',
	imports: [
		SharedModule,
		StepperModule,
	],
	templateUrl: './new-compass-steps.html',
	styleUrl: './new-compass-steps.scss',
	encapsulation: ViewEncapsulation.None,
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class NewCompassSteps extends BaseAppComponent implements OnChanges {
	@Input() currentStep: number = 1;
	@Output() stepClicked = new EventEmitter<number>();

	ngOnChanges(changes: SimpleChanges): void {
		this.refresh();
	}

	public onStepClick(step: number): void {
		// Only allow clicking on steps we've already reached
		if (step <= this.currentStep) {
			this.stepClicked.emit(step);
		}
	}
}

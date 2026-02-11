import { ChangeDetectionStrategy, Component, EventEmitter, Input, Output, ViewEncapsulation } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
  selector: 'app-new-compass-step-buttons',
  standalone: true,
  imports: [
		SharedModule,
	],
  templateUrl: './new-compass-step-buttons.html',
  styleUrl: './new-compass-step-buttons.scss',
	encapsulation: ViewEncapsulation.None,
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class NewCompassStepButtons extends BaseAppComponent {
  @Input() showPrevious = false;
  @Input() enableNext = false;

  @Output() previousClicked = new EventEmitter<void>();
  @Output() nextClicked = new EventEmitter<void>();

  onPrevious() {
    this.previousClicked.emit();
  }

  onNext() {
    this.nextClicked.emit();
  }
}

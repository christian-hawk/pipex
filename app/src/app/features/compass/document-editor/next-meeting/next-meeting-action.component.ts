import { Component, EventEmitter, Input, Output } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

export interface NextMeetingActionData {
	checked: boolean;
	action: string;
}

@Component({
	selector: 'app-next-meeting-action',
	imports: [
		SharedModule,
	],
	styles: `
	.form-row {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}
	.form-row > .item-input {
		flex: 1 1 0%;
		min-width: 0;
	}
	.form-row > .item,
	.form-row > .item-check,
	.form-row > .item-action {
		flex: 0 0 auto;
	}
	`,
	template: `
	<div class="form-row">
		<span class="item">
			{{ +actionIndex + 1 }}.
		</span>
		<div class="item-check">
			<app-checkbox id="recap-item" />
		</div>
		<app-input
			class="item-input"
			type="text"
			placeholder="Action item..."
		/>
		<div class="item-action" (click)="onRemoveClick.emit(true)">
			<fa-icon [icon]="['fas', 'trash']" />
		</div>
	</div>
	`,
})
export class NextMeetingAction extends BaseAppComponent {
	@Input() collapsed: boolean = true;
	@Input() actionIndex: number = 0;
	@Output() onRemoveClick: EventEmitter<boolean> = new EventEmitter<boolean>();
}

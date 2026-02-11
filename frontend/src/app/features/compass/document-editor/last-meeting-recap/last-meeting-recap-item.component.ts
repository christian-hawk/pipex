import { Component, EventEmitter, Input, Output } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

export type recapItem = {
  checked: boolean;
  date: string;
  description: string;
};

@Component({
	selector: 'app-last-meeting-recap-item',
	imports: [
		SharedModule,
	],
	styles: `
.form-row {
	display: flex;
	justify-content: space-between;
	align-items: center;
	gap: 8px;
	.item-check,
	.item-action {
		flex: 0;
		width: 30px;
		height: 30px;
	}
	.item-check {
		margin-top: -10px
	}
	.item-desc {
		flex: 1 1 0%;
		min-width: 0;
	}
	.item-date {
		flex: 0 0 auto;
	}
	.item-action {
		margin-top: -10px;
		cursor: pointer;
	}
}
	`,
	template: `
	@if(item) {
		<div class="form-row">
			<div class="item-check">
				<app-checkbox id="recap-item" [checked]="item.checked" />
			</div>
			<app-input
				class="item-date"
				type="date"
				[value]="item.date"
			/>
			<app-input
				type="text"
				class="item-desc"
				placeholder="Description"
				[value]="item.description"
			/>
			<div class="item-action" (click)="onRemoveClick.emit(true)">
				<fa-icon [icon]="['fas', 'trash']" />
			</div>
		</div>
	}
	`,
})
export class LastMeetingRecapItem extends BaseAppComponent {
	@Input() collapsed: boolean = true;
	@Input({ required: true }) item!: recapItem;
	@Output() onRemoveClick: EventEmitter<boolean> = new EventEmitter<boolean>();

}

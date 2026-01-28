import { Component, EventEmitter, Output } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { PanelModule } from 'primeng/panel';

export interface QaNoteItemData {
	question: string;
	answer: string;
}

@Component({
	selector: 'app-qa-note-item',
	imports: [ SharedModule, PanelModule ],
	styles: `
	.info-card {
		display: flex;
		flex-direction: row;
		justify-content: space-between;
		align-items: center;
		gap: 10px;
		.form-row {
			flex: 1 1 0%;
			min-width: 0;
			flex-direction: column;
			gap: 2px;
		}
		.item-action {
			flex: 0;
			width: 30px;
			height: 30px;
			cursor: pointer;
		}
	}
	`,
	template: `
	<div class="info-card">
		<div class="form-row">
			<app-input
				placeholder="Client Question..."
			/>
			<app-text
				placeholder="Answer..."
			/>
		</div>
		<div class="item-action" (click)="onRemoveClick.emit(true)">
			<fa-icon icon="trash" />
		</div>
	</div>
	`,
})
export class QaNoteItem {
	@Output() onRemoveClick: EventEmitter<boolean> = new EventEmitter<boolean>();

}

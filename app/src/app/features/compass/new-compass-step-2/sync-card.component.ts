import { Component, EventEmitter, Input, Output } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { PanelModule } from 'primeng/panel';

export interface SyncCardData {
	type: "redtail" | "orion" | "schwab";
	status?: string;
	last_sync?: string;
	records?: number;
}

@Component({
	selector: 'app-sync-card',
	imports: [ SharedModule, PanelModule ],
	styles: `
	.source-card {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		height: 140px;
		background-color: #F3FBF6;
		border: 1px solid green;
		.source-header {
			width: 100%;
			display: flex;
			flex-direction: row;
			justify-content: space-between;
			fa-icon {
				color: green;
			}
		}
		.status {
			margin-top: 5px;
			font-weight: bold;
		}
	}
	`,
	template: `
	<div class="source-card info-card">
		<div class="source-header">
			<app-badge [type]="data.type" />
			<fa-icon icon="check-circle" />
		</div>
		<span class="status">{{ data.status }}</span>
		<span class="last-sync">Last sync: {{ data.last_sync }}</span>
		<span class="records">{{ data.records }} records</span>
	</div>
	`,
})
export class SyncCard {
	@Input({ required: true }) data!: SyncCardData
}

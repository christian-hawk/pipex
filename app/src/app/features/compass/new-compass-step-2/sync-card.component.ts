import { Component, EventEmitter, Input, Output } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { PanelModule } from 'primeng/panel';

export interface SyncCardData {
	type: "redtail" | "orion" | "schwab";
	status?: string;
	state?: "syncing" | "synced" | "failed";
	last_sync?: Date;
	records?: number;
}

@Component({
	selector: 'app-sync-card',
	imports: [SharedModule, PanelModule],
	styles: `
		.source-card {
			display: inline-block;
			flex-direction: column;
			align-items: flex-start;
			height: 140px;
			background-color: #F3FBF6;
			border: 1px solid green;
			width: 25%;
			margin-right: 2rem;
			.source-header {
				width: 100%;
				display: flex;
				flex-direction: row;
				justify-content: space-between;
				fa-icon {
					color: green;
				}
				/* fallback spin for refresh icon */
				fa-icon[icon="refresh"][animation="spin"] {
					animation: fa-spin 2s linear infinite;
					display: inline-block;
				}
				fa-icon[icon="exclamation-circle"] {
					color: red;
				}
			}
			.status {
				margin-top: 5px;
				font-weight: bold;
			}
		}
		@keyframes fa-spin {
			0% { transform: rotate(0deg); }
			100% { transform: rotate(360deg); }
		}
	   `,
	template: `
	<div class="source-card info-card">
		<div class="source-header">
			<app-badge [type]="data.type" />
			@if(data.status == "Loading...") {
				<fa-icon icon="refresh" animation="spin" />
			} @else {
				@if(data.status == "Failed") {
					<fa-icon icon="exclamation-circle" />
				} @else {
					<fa-icon icon="check-circle" />
				}
			}
		</div>
		<span class="status">{{ data.status }}</span>
		@if(data.last_sync) {
			<span class="last-sync">Last sync: {{ data.last_sync | date: 'short' }}</span>
		}
		@if(data.records) {
			<span class="records">{{ data.records }} records</span>
		}
	</div>
	`,
})
export class SyncCard {
	@Input({ required: true }) data!: SyncCardData
}

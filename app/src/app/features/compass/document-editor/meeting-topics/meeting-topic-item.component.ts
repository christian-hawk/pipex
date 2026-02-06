import { Component, EventEmitter, Input, OnChanges, OnInit, Output, SimpleChanges, ViewEncapsulation } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { PanelModule } from 'primeng/panel';

export interface MeetingTopicData {
	type: "growth" | "income" | "estate" | "tax" | "other";
	hideContent?: boolean;
	checked?: boolean;
	title?: string;
	notes?: string;
	live_notes?: string;
	checks?: string[];
	priority?: string;
	duration?: number;
	talking_points?: string[];
	action_items?: string[];
	generated?: boolean;
	topic_id?: string;
	data_points?: any;
}

@Component({
	selector: 'app-meeting-topics-item',
	imports: [
		SharedModule,
		PanelModule,
	],
	templateUrl: './meeting-topic-item.component.html',
	styleUrl: './meeting-topic-item.component.scss',
	encapsulation: ViewEncapsulation.None,
})
export class MeetingTopicsItem extends BaseAppComponent implements OnInit, OnChanges {
	@Input() type: "growth" | "income" | "estate" | "tax" | "other" = "other";
	@Input() index: number = 0;
	@Output() onRemoveClick: EventEmitter<number> = new EventEmitter<number>();
	@Output() onFieldChange: EventEmitter<{field: string, value: any}> = new EventEmitter();
	@Input() hideContent: boolean = false;
	@Input() title?: string;
	@Input() notes?: string;
	@Input() priority?: string;
	@Input() duration?: number;
	@Input() talking_points?: string[];
	@Input() action_items?: string[];
	public data: MeetingTopicData = { type: "other" };

	ngOnInit(): void {
		this.process();
	}
	ngOnChanges(changes: SimpleChanges): void {
		this.process();
	}

	public process() {
		this.data = { 
			type: this.type,
			title: this.title,
			notes: this.notes,
			priority: this.priority,
			duration: this.duration,
			talking_points: this.talking_points,
			action_items: this.action_items
		};
		
		// Use provided title or default based on type
		if (!this.data.title) {
			switch(this.type) {
				case "growth":
					this.data.title = "Growth Department Review";
					break;
				case "income":
					this.data.title = "Income Department Review";
					break;
				case "estate":
					this.data.title = "Estate/Beneficiary/Vulnerability";
					break;
				case "tax":
					this.data.title = "Tax Planning";
					break;
				case "other":
					this.data.title = "Topic " + (+this.index + 1);
					break;
			}
		}
	}
	
	public updateField(field: string, value: any): void {
		this.onFieldChange.emit({field, value});
	}

	public expand = () => this.hideContent = false;
	public collapse = () => this.hideContent = true;

	public remove(): void {
		this.onRemoveClick.emit(this.index);
	}


}

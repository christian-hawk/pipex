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
	@Input() hideContent: boolean = false;
	public data: MeetingTopicData = { type: "other" };

	ngOnInit(): void {
		this.process();
	}
	ngOnChanges(changes: SimpleChanges): void {
		this.process();
	}

	public process() {
		this.data	= { type: this.type };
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

	public expand = () => this.hideContent = false;
	public collapse = () => this.hideContent = true;

	public remove(): void {
		this.onRemoveClick.emit(this.index);
	}


}

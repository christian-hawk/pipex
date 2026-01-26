import { ChangeDetectionStrategy, Component, Input, OnInit } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { MeetingTopicData, MeetingTopicsItem } from './meeting-topic-item.component';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { TableModule } from "primeng/table";

@Component({
	selector: 'app-meeting-topics',
	imports: [
    SharedModule,
    MeetingTopicsItem,
    TableModule
],
	templateUrl: './meeting-topics.html',
	styleUrl: './meeting-topics.scss',
	changeDetection: ChangeDetectionStrategy.Default,
})
export class MeetingTopics extends BaseAppComponent implements OnInit {
	@Input() collapsed: boolean = true;
	public topics: MeetingTopicData[] = [];

	ngOnInit(): void {
		this.topics = [
			{ type: "growth", hideContent: false },
			{ type: "income", hideContent: true },
			{ type: "estate", hideContent: true },
			{ type: "tax", hideContent: true },
		];
	}

	public addTopic(): void {
		this.topics.push({ type: "other", hideContent: false });
	}
	public removeTopic(index: number) {
		console.log("removing ", index);
		this.topics.splice(index, 1);
		console.log(this.topics);
		this.refresh();
	}


}

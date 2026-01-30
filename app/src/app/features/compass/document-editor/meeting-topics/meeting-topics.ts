import { ChangeDetectionStrategy, Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { MeetingTopicData, MeetingTopicsItem } from './meeting-topic-item.component';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';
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

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.topics = [
			{ type: "growth", hideContent: false },
			{ type: "income", hideContent: true },
			{ type: "estate", hideContent: true },
			{ type: "tax", hideContent: true },
		];
    this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
      this.onChange.emit(change);
    });
	}

	public addTopic(): void {
		this.topics.push({ type: "other", hideContent: false });
    this.onFieldChange('topics', this.topics);
	}
	public removeTopic(index: number) {
		console.log("removing ", index);
		this.topics.splice(index, 1);
		console.log(this.topics);
		this.refresh();
    this.onFieldChange('topics', this.topics);
	}

	public onFieldChange(field: any, value: any) {
		this.changeSubject.next({ field, value });
	}
}


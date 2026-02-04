import { ChangeDetectionStrategy, Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { LastMeetingRecapItem } from './last-meeting-recap-item.component';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

type recapItem = {
  checked: boolean;
  date: string;
  description: string;
};

@Component({
	selector: 'app-last-meeting-recap',
	imports: [
		SharedModule,
		LastMeetingRecapItem,
	],
	templateUrl: './last-meeting-recap.html',
	styleUrl: './last-meeting-recap.scss',
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class LastMeetingRecap extends BaseAppComponent implements OnInit {
	@Input() collapsed: boolean = true;
	public theyDid: recapItem[] = [];
	public weDid: recapItem[] = [];

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.addThey();
		this.addWe();
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	public addThey() {
		this.theyDid.push({
			checked: false,
			date: '',
			description: '',
		});
		this.refresh();
		this.onFieldChange('theyDid', this.theyDid);
	}

	public addWe() {
		this.weDid.push({
			checked: false,
			date: '',
			description: '',
		});
		this.refresh();
		this.onFieldChange('weDid', this.weDid);
	}

	public removeThey(index: number) {
		this.theyDid.splice(index, 1);
		this.refresh();
		this.onFieldChange('theyDid', this.theyDid);
	}

	public removeWe(index: number) {
		this.weDid.splice(index, 1);
		this.refresh();
		this.onFieldChange('weDid', this.weDid);
	}

	 public onFieldChange(field: any, value: any) {
		this.changeSubject.next({ field, value });
	}
}


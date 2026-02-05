import { ChangeDetectionStrategy, Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { LastMeetingRecapItem, recapItem } from './last-meeting-recap-item.component';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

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
	@Input({ required: true }) recap!: {
		whatTheyDid?: string[];
		whatEvexiaDid?: string[];
		documentsRequested?: string[];
	};
	public documentsRequested?: string;
	public theyDid: recapItem[] = [];
	public weDid: recapItem[] = [];

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
		this.process();
	}

	private process() {
		console.log("processing ", this.recap);
		this.manageThey();
		this.manageWe();
		this.documentsRequested = this.recap.documentsRequested?.join(', ') ?? '';
		this.refresh();
	}

	private manageThey() {
		const what = this.recap.whatTheyDid;
		if (!what || what.length === 0) {
			this.addThey();
		} else {
			this.theyDid = what.map(i => {
				return {
					checked: true,
					date: '',
					description: i,
				};
			});
		}
		console.log(this.theyDid);
	}
	private manageWe() {
		const what = this.recap.whatEvexiaDid;
		if (!what || what.length === 0) {
			this.addWe();
		} else {
			this.weDid = what.map(i => {
				return {
					checked: true,
					date: '',
					description: i,
				};
			});
		}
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
	public documentsRequestedChange(value: string) {
		const docs = value.split(',');
		this.onFieldChange('lastMeetingRecap.documentsRequested', docs);
	}
}


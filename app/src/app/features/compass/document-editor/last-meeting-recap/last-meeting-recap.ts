import { ChangeDetectionStrategy, Component, Input, OnInit, OnChanges, Output, EventEmitter } from '@angular/core';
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
export class LastMeetingRecap extends BaseAppComponent implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;
	public theyDid: recapItem[] = [];
	public weDid: recapItem[] = [];
	public documentsRequested: string = '';

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
		this.initializeFields();
	}

	ngOnChanges(): void {
		this.initializeFields();
	}

	private initializeFields(): void {
		if (this.compass) {
			this.theyDid = this.compass.they_did || [];
			this.weDid = this.compass.we_did || [];
			this.documentsRequested = this.compass.documents_requested || '';
		}
		
		// Ensure at least one item in each array
		if (this.theyDid.length === 0) {
			this.addThey();
		}
		if (this.weDid.length === 0) {
			this.addWe();
		}
		
		this.refresh();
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
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'theyDid':
				this.theyDid = value;
				field = 'they_did';
				break;
			case 'weDid':
				this.weDid = value;
				field = 'we_did';
				break;
			case 'documentsRequested':
				this.documentsRequested = value;
				field = 'documents_requested';
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}


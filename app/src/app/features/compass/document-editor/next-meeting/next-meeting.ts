import { Component, Input, OnInit, OnChanges, Output, EventEmitter } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { NextMeetingAction, NextMeetingActionData } from './next-meeting-action.component';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
  selector: 'app-next-meeting',
  imports: [
		SharedModule,
		NextMeetingAction,
	],
  templateUrl: './next-meeting.html',
  styleUrl: './next-meeting.scss',
})
export class NextMeeting extends BaseAppComponent implements OnInit, OnChanges {
	@Input() collapsed: boolean = true;
	@Input() compass: any;
	public actions: NextMeetingActionData[] = [];
	public showStrategist: boolean = false;
	public strategistName: string = '';
	public nextMeetingDateTime: string = '';
	public meetingType: string = '';
	public location: string = '';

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
			this.actions = this.compass.next_meeting_actions || [];
			this.showStrategist = this.compass.show_strategist || false;
			this.strategistName = this.compass.strategist_name || '';
			this.nextMeetingDateTime = this.compass.next_meeting_date_time || '';
			this.meetingType = this.compass.meeting_type || '';
			this.location = this.compass.location || '';
		}
		
		// Ensure at least one action exists
		if (this.actions.length === 0) {
			this.addAction();
		}
		
		this.refresh();
	}

	public addAction() {
		this.actions.push({
			checked: false,
			action: '',
		});
		this.refresh();
    this.onFieldChange('actions', this.actions);
	}

	public removeAction(index: number) {
		this.actions.splice(index, 1);
		this.refresh();
		this.onFieldChange('actions', this.actions);
	}

	public onFieldChange(field: any, value: any) {
		// Update local value and map to snake_case for backend
		switch(field) {
			case 'actions':
				this.actions = value;
				field = 'next_meeting_actions';
				break;
			case 'showStrategist':
				this.showStrategist = value;
				field = 'show_strategist';
				break;
			case 'strategistName':
				this.strategistName = value;
				field = 'strategist_name';
				break;
			case 'nextMeetingDateTime':
				this.nextMeetingDateTime = value;
				field = 'next_meeting_date_time';
				break;
			case 'meetingType':
				this.meetingType = value;
				field = 'meeting_type';
				break;
			case 'location':
				this.location = value;
				break;
		}
		
		this.changeSubject.next({ field, value });
	}
}


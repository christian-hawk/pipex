import { Component, Input, OnInit, Output, EventEmitter } from '@angular/core';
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
export class NextMeeting  extends BaseAppComponent implements OnInit {
	@Input() collapsed: boolean = true;
	public actions: NextMeetingActionData[] = [];
	public showStrategist: boolean = false;

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	ngOnInit(): void {
		this.addAction();
    this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
      this.onChange.emit(change);
    });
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
		this.changeSubject.next({ field, value });
	}
}


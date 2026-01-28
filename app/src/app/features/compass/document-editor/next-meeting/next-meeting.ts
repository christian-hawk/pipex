import { Component, Input, OnInit } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { NextMeetingAction, NextMeetingActionData } from './next-meeting-action.component';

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

	ngOnInit(): void {
		this.addAction();
	}

	public addAction() {
		this.actions.push({
			checked: false,
			action: '',
		});
		this.refresh();
	}

	public removeAction(index: number) {
		this.actions.splice(index, 1);
		this.refresh();
	}

}

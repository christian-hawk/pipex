import { ChangeDetectionStrategy, Component, Input, OnInit } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { LastMeetingRecapItem } from './last-meeting-recap-item.component';

interface recapItem {
	checked: boolean;
	date: string;
	description: string;
}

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

	ngOnInit(): void {
		this.addThey();
		this.addWe();
	}

	public addThey() {
		this.theyDid.push({
			checked: false,
			date: '',
			description: '',
		});
		this.refresh();
	}

	public addWe() {
		this.weDid.push({
			checked: false,
			date: '',
			description: '',
		});
		this.refresh();
	}

	public removeThey(index: number) {
		this.theyDid.splice(index, 1);
		this.refresh();
	}

	public removeWe(index: number) {
		this.weDid.splice(index, 1);
		this.refresh();
	}

}

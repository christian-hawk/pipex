import { Component, Input, OnInit } from '@angular/core';
import { iClient } from '@app/features/clients/client.interface';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { ClientInfo } from "./client-info/client-info";
import { IncomeDepartment } from "./income-department/income-department";
import { EstateInfo } from './estate-info/estate-info';
import { VulnerableStatus } from './vulnerable-status/vulnerable-status';
import { TaxInfo } from './tax-info/tax-info';
import { LastMeetingRecap } from "./last-meeting-recap/last-meeting-recap";
import { WealthJourney } from './wealth-journey/wealth-journey';
import { OperationsHousekeeping } from './operations-housekeeping/operations-housekeeping';
import { MeetingTopics } from "./meeting-topics/meeting-topics";
import { QaNotes } from './qa-notes/qa-notes';
import { NextMeeting } from './next-meeting/next-meeting';
import { MeetingCompletion } from './meeting-completion/meeting-completion';
import { CompassService } from '../compass.service';
import { CompassApi } from '../compass.api';

@Component({
	selector: 'app-document-editor',
	imports: [
		SharedModule,
		ClientInfo,
		IncomeDepartment,
		EstateInfo,
		VulnerableStatus,
		TaxInfo,
		LastMeetingRecap,
		WealthJourney,
		OperationsHousekeeping,
		MeetingTopics,
		QaNotes,
		NextMeeting,
		MeetingCompletion,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './document-editor.html',
	styleUrl: './document-editor.scss',
})
export class DocumentEditor extends BaseAppComponent implements OnInit {
	@Input({ required: true }) client!: iClient;
	public session: string = "";
	public lastSave?: Date;

	constructor(
		private service: CompassService,
	) { super(); }

	ngOnInit(): void {
	}

	public save(data: any) {
		this.setLoading(true);
		this.service.updateFields(this.session, data)
			.then((res) => {
				this.lastSave = new Date();
				this.setLoading(false);
			})
			.catch((err) => {
				this.setLoading(false);
			});
	}

}

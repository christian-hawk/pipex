import { Component, Input, OnInit } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-meeting-completion',
	imports: [
		SharedModule,
	],
	templateUrl: './meeting-completion.html',
	styleUrl: './meeting-completion.scss',
})
export class MeetingCompletion extends BaseAppComponent {
	@Input() collapsed: boolean = true;

}

import { Component, Input, Output, EventEmitter } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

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

	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	constructor() {
		super();
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	onFieldChange(field: any, value: any) {
		this.changeSubject.next({ field, value });
	}
}


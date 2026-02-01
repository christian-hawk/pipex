import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';

import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { iClient } from '@app/features/clients/client.interface';

import { ChipModule } from 'primeng/chip';
import { CompassService } from '../../compass.service';
import { CompassApi } from '../../compass.api';
import { AdvisorsChips } from '../advisors-chips/advisors-chips';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';
import { debounceTime, Subject } from 'rxjs';

@Component({
	selector: 'app-client-info',
	imports: [
		SharedModule,
		ChipModule,
		AdvisorsChips,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './client-info.html',
	styleUrl: './client-info.scss',
})
export class ClientInfo extends BaseAppComponent implements OnInit {
	@Input() collapsed: boolean = true;
	@Input({ required: true }) client!: iClient;
	public advisors: iSelectOption[] = [];

	@Output() onChange: EventEmitter<any> = new EventEmitter<any>();
	private changeSubject: Subject<any> = new Subject<any>();

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
		this.loadAdvisors();
	}

	public async loadAdvisors() {
		const advs = await this.compassService.getAdvisors();
		this.advisors = advs
			.map(advisor => {
				return {
					label: advisor, value: advisor
				};
			});
	}

	public onFieldChange(field: any, value: any) {
		console.log("field change ", field);
		this.changeSubject.next({ field, value });
	}

}

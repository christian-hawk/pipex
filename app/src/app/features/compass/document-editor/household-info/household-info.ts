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
import { iCompassClient, iCompassMeeting } from '../../compass.interface';
import { ClientInfo } from '../client-info/client-info';

@Component({
	selector: 'app-household-info',
	imports: [
		SharedModule,
		ChipModule,
		AdvisorsChips,
		ClientInfo,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './household-info.html',
	styleUrl: './household-info.scss',
})
export class HouseholdInfo extends BaseAppComponent implements OnInit {
	@Input() collapsed: boolean = true;
	@Input({ required: true }) meeting!: iCompassMeeting;
	@Input({ required: true }) clients!: iCompassClient[];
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
		console.log(this.meeting);
	}

	public async loadAdvisors() {
		const advs = await this.compassService.getAdvisors();
		this.advisors = advs
			.map(advisor => {
				return {
					label: advisor.displayName ?? advisor.userId!, value: advisor.userId!
				};
			});
	}

	public onFieldChange(field: string, value: any) {
		this.changeSubject.next({ field , value });
	}

	public clientChange(index:number, change: { field: string, value: any }) {
		this.onFieldChange(`household.clients[${index}].${change.field}`, change.value);
	}

}

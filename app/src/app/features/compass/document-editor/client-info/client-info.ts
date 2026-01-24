import { Component, Input, OnInit } from '@angular/core';

import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { iClient } from '@app/features/clients/client.interface';

import { ChipModule } from 'primeng/chip';
import { CompassService } from '../../compass.service';
import { CompassApi } from '../../compass.api';
import { AdvisorsChips } from '../advisors-chips/advisors-chips';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';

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

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.advisors = this.compassService.getAdvisors()
			.map(advisor => {
				return {
					label: advisor, value: advisor
				};
			});
	}

}

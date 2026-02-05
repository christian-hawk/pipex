import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { debounceTime, Subject } from 'rxjs';
import { ChipModule } from 'primeng/chip';
import { PanelModule } from 'primeng/panel';

import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { CompassService } from '../../compass.service';
import { CompassApi } from '../../compass.api';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';
import { iCompassClient } from '../../compass.interface';

@Component({
	selector: 'app-client-info',
	imports: [
		SharedModule,
		ChipModule,
		PanelModule,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './client-info.html',
	styleUrl: './client-info.scss',
})
export class ClientInfo extends BaseAppComponent implements OnInit {
	@Input() hideContent: boolean = false;
	@Input({ required: true }) client!: iCompassClient;

	@Output() onChange: EventEmitter<any> = new EventEmitter<any>();
	private changeSubject: Subject<any> = new Subject<any>();

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	public onFieldChange(field: string, value: any) {
		this.changeSubject.next({ field, value });
	}

}

import { Component, Input, Output, EventEmitter } from '@angular/core';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';
import { SharedModule } from '@app/shared/shared.module';
import { Subject } from 'rxjs';
import { debounceTime } from 'rxjs/operators';

@Component({
  selector: 'app-vulnerable-status',
  imports: [
		SharedModule,
	],
  templateUrl: './vulnerable-status.html',
  styleUrl: './vulnerable-status.scss',
})
export class VulnerableStatus {
	@Input() collapsed: boolean = true;
	public poaStatusOptions: iSelectOption[] = [
		{ label: "Active", value: "active" },
		{ label: "Springing", value: "springing" },
		{ label: "None", value: "none" },
	];
	@Output() onChange = new EventEmitter<any>();
	private changeSubject = new Subject<any>();

	constructor() {
		this.changeSubject.pipe(debounceTime(500)).subscribe(change => {
			this.onChange.emit(change);
		});
	}

	 onFieldChange(field: any, value: any) {
		this.changeSubject.next({ field, value });
	}
}


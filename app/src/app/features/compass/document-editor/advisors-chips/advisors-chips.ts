import { Component, Input, OnInit, OnChanges, Output, EventEmitter, ViewEncapsulation } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { CompassService } from '../../compass.service';
import { SharedModule } from '@app/shared/shared.module';
import { ChipModule } from 'primeng/chip';
import { CompassApi } from '../../compass.api';

@Component({
	selector: 'app-advisors-chips',
	imports: [
		SharedModule,
		ChipModule,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './advisors-chips.html',
	styleUrl: './advisors-chips.scss',
	encapsulation: ViewEncapsulation.None,
})
export class AdvisorsChips extends BaseAppComponent implements OnInit, OnChanges {
	@Input() type: "preparation" | "reviewers" = "reviewers";
	@Input() fieldName: string = 'advisors';
	@Input() value: string[] = [];
	@Output() onChange = new EventEmitter<any>();
	
	public advisors: string[] = [];
	public selected: string[] = [];

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.loadAdvisors();
		// Initialize selected from input value
		if (this.value && this.value.length > 0) {
			this.selected = [...this.value];
		}
	}

	ngOnChanges(): void {
		// Update selected when value changes
		if (this.value && this.value.length > 0) {
			this.selected = [...this.value];
		}
	}

	public async loadAdvisors() {
		this.advisors = await this.compassService.getAdvisors();
	}

	public toggleAdvisor(advisor: string) {
		const idx = this.selected.indexOf(advisor);
		if (idx > -1) {
			this.selected.splice(idx, 1);
		} else {
			this.selected.push(advisor);
		}
		this.refresh();
		
		// Emit the change
		this.onChange.emit({
			field: this.fieldName,
			value: this.selected
		});
	}

}

import { Component, Input } from '@angular/core';
import { iSelectOption } from '@app/shared/components/forms/select/select.component';
import { SharedModule } from '@app/shared/shared.module';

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
}

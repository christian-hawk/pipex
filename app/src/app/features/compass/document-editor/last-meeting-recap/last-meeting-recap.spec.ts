import { ComponentFixture, TestBed } from '@angular/core/testing';

import { LastMeetingRecap } from './last-meeting-recap';

describe('LastMeetingRecap', () => {
  let component: LastMeetingRecap;
  let fixture: ComponentFixture<LastMeetingRecap>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LastMeetingRecap]
    })
    .compileComponents();

    fixture = TestBed.createComponent(LastMeetingRecap);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
